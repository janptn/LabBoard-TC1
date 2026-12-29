// LabBoard TC1 — one local page, native BLE and a Windows Save As dialog.
#include <windows.h>
#include <commdlg.h>
#include <shlobj.h>
#include <dwmapi.h>
#include <wrl.h>
#include <WebView2.h>
#include <atomic>
#include <filesystem>
#include <fstream>
#include <memory>
#include <string>
#include <string_view>
#include "ble.h"

using Microsoft::WRL::Callback;
using Microsoft::WRL::ComPtr;

namespace {
constexpr UINT deliver = WM_APP + 42;
constexpr UINT failed = WM_APP + 43;
constexpr UINT finish = WM_APP + 44;
constexpr UINT saveFile = WM_APP + 45;
std::atomic<HWND> target{};
ComPtr<ICoreWebView2> page;
ComPtr<ICoreWebView2Controller> controller;
bool demo = false, test = false, check = false, ready = false;
std::wstring pending;
std::filesystem::path languageFile;
bool german = false;
int resultCode = 0;

bool readGerman(const std::filesystem::path& path){
    std::ifstream input(path, std::ios::binary);
    char code[3]{};
    input.read(code, sizeof(code));
    return input.gcount()==2 && code[0]=='d' && code[1]=='e';
}

bool writeLanguage(const std::filesystem::path& path, bool de){
    std::ofstream output(path, std::ios::binary|std::ios::trunc);
    output << (de ? "de" : "en");
    output.close();
    return output.good();
}

bool testLanguage(const std::filesystem::path& dir){
    // Test both preferences without changing the user's selection.
    wchar_t path[MAX_PATH]{};
    if(!GetTempFileNameW(dir.c_str(),L"tc1",0,path))return false;
    bool ok=!readGerman(path) && writeLanguage(path,true) && readGerman(path)
        && writeLanguage(path,false) && !readGerman(path);
    return DeleteFileW(path) && ok;
}

std::wstring content(){
    auto resource = FindResourceW(nullptr, MAKEINTRESOURCEW(101), RT_RCDATA);
    auto bytes = static_cast<LPCCH>(LockResource(LoadResource(nullptr,resource)));
    auto size = SizeofResource(nullptr,resource);
    int chars = MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,bytes,size,nullptr,0);
    std::wstring html(chars,L'\0');
    if(chars) MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,bytes,size,html.data(),chars);
    return html;
}

void resize(HWND hwnd){
    RECT r{};
    if(controller && GetClientRect(hwnd,&r)) controller->put_Bounds(r);
}

void send(const std::wstring& text){
    if(page) page->PostWebMessageAsString(text.c_str());
}

void fail(){
    PostMessageW(target.load(),failed,0,0);
}

void save(HWND hwnd){
    auto message=std::move(pending);
    pending.clear();
    const bool csv=message.starts_with(L"save csv ");
    const size_t offset=csv?9:10;
    if(message.size()<=offset) return send(L"saved error");
    SYSTEMTIME now{};
    GetLocalTime(&now);
    wchar_t path[32768]{};
    swprintf_s(path,L"TC1-%04u-%02u-%02u-%02u%02u%02u.%s",
        now.wYear,now.wMonth,now.wDay,now.wHour,now.wMinute,now.wSecond,csv?L"csv":L"json");
    OPENFILENAMEW dialog{sizeof(dialog)};
    dialog.hwndOwner=hwnd;
    dialog.lpstrTitle=german?L"Messreihe speichern":L"Save readings";
    dialog.lpstrFilter=csv
        ? (german?L"CSV-Tabelle (*.csv)\0*.csv\0":L"CSV table (*.csv)\0*.csv\0")
        : (german?L"JSON-Messreihe (*.json)\0*.json\0":L"JSON readings (*.json)\0*.json\0");
    dialog.lpstrFile=path;
    dialog.nMaxFile=static_cast<DWORD>(std::size(path));
    dialog.lpstrDefExt=csv?L"csv":L"json";
    dialog.Flags=OFN_OVERWRITEPROMPT|OFN_NOCHANGEDIR|OFN_PATHMUSTEXIST|OFN_EXPLORER|OFN_NOREADONLYRETURN;
    if(!GetSaveFileNameW(&dialog))return send(CommDlgExtendedError()?L"saved error":L"saved cancel");
    auto ext=std::filesystem::path(path).extension().wstring();
    if(_wcsicmp(ext.c_str(),csv?L".csv":L".json")!=0)return send(L"saved error");
    const auto text=message.c_str()+offset;
    int count=WideCharToMultiByte(CP_UTF8,0,text,-1,nullptr,0,nullptr,nullptr);
    if(count<=1)return send(L"saved error");
    std::string bytes(count,'\0');
    WideCharToMultiByte(CP_UTF8,0,text,-1,bytes.data(),count,nullptr,nullptr);
    std::wstring temporary=std::wstring(path)+L".part-"+std::to_wstring(GetCurrentProcessId());
    HANDLE file=CreateFileW(temporary.c_str(),GENERIC_WRITE,0,nullptr,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,nullptr);
    if(file==INVALID_HANDLE_VALUE)return send(L"saved error");
    DWORD written=0;
    bool ok=WriteFile(file,bytes.data(),count-1,&written,nullptr)&&written==DWORD(count-1)&&FlushFileBuffers(file);
    CloseHandle(file);
    if(!ok||!MoveFileExW(temporary.c_str(),path,MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)){
        DeleteFileW(temporary.c_str());
        return send(L"saved error");
    }
    send(L"saved ok");
}

HRESULT receive(ICoreWebView2*,ICoreWebView2WebMessageReceivedEventArgs* args){
    LPWSTR raw=nullptr;
    if(FAILED(args->TryGetWebMessageAsString(&raw))||!raw)return S_OK;
    std::wstring message(raw);
    CoTaskMemFree(raw);
    if(message==L"ready"&&!ready){
        ready=true;
        std::wstring mode=test?L"ready test":check?L"ready check":demo?L"ready demo":L"ready live";
        send(mode+(german?L" de":L" en"));
    }else if(!test && (message==L"language en" || message==L"language de")){
        german=message==L"language de";
        if(!writeLanguage(languageFile,german))send(L"language-error");
    }else if(check && message==L"checked notify"){
        resultCode=0;
        PostMessageW(target.load(),finish,0,0);
    }else if(check && message==L"checked read"){
        resultCode=6;
    }else if(message==L"start"&&!test)radio::start();
    else if(message==L"stop")radio::stop();
    else if(message==L"quit")PostMessageW(target.load(),finish,0,0);
    else if(test&&(message==L"test-ok"||message==L"test-failed")){
        resultCode=message==L"test-ok"?0:2;
        PostMessageW(target.load(),finish,0,0);
    }else if((message.starts_with(L"save csv ")||message.starts_with(L"save json "))&&pending.empty()){
        pending=std::move(message);
        PostMessageW(target.load(),saveFile,0,0);
    }
    return S_OK;
}

HRESULT attach(HRESULT hr,ICoreWebView2Controller* ctrl){
    if(FAILED(hr)||!ctrl||!target.load()) { fail();return S_OK; }
    controller=ctrl;
    if(FAILED(ctrl->get_CoreWebView2(&page))||!page){ fail();return S_OK; }
    resize(target.load());
    ComPtr<ICoreWebView2Settings> settings;
    if(SUCCEEDED(page->get_Settings(&settings))){
        settings->put_AreDevToolsEnabled(FALSE);
        settings->put_AreDefaultContextMenusEnabled(FALSE);
        settings->put_IsStatusBarEnabled(FALSE);
        settings->put_IsZoomControlEnabled(TRUE);
        settings->put_IsWebMessageEnabled(TRUE);
    }
    EventRegistrationToken token{};
    page->add_WebMessageReceived(Callback<ICoreWebView2WebMessageReceivedEventHandler>(receive).Get(),&token);
    // Only the single NavigateToString issued below can initiate navigation.
    page->add_NavigationStarting(Callback<ICoreWebView2NavigationStartingEventHandler>(
        [](ICoreWebView2*,ICoreWebView2NavigationStartingEventArgs* event){
            static bool navigated=false;
            if(navigated)event->put_Cancel(TRUE);
            navigated=true;
            return S_OK;
        }).Get(),&token);
    page->add_NavigationCompleted(Callback<ICoreWebView2NavigationCompletedEventHandler>(
        [](ICoreWebView2*,ICoreWebView2NavigationCompletedEventArgs* event){
            BOOL ok=FALSE;
            event->get_IsSuccess(&ok);
            if(!ok&&!ready)fail();
            return S_OK;
        }).Get(),&token);
    page->add_NewWindowRequested(Callback<ICoreWebView2NewWindowRequestedEventHandler>(
        [](ICoreWebView2*,ICoreWebView2NewWindowRequestedEventArgs* event){
            event->put_Handled(TRUE);return S_OK;
        }).Get(),&token);
    auto html=content();
    if(html.empty()||FAILED(page->NavigateToString(html.c_str())))fail();
    return S_OK;
}

void launch(HWND hwnd){
    PWSTR data=nullptr;
    if(FAILED(SHGetKnownFolderPath(FOLDERID_LocalAppData,0,nullptr,&data)))return fail();
    std::filesystem::path dir=std::filesystem::path(data)/L"LabBoard-TC1"/L"WebView";
    CoTaskMemFree(data);
    std::error_code error;
    std::filesystem::create_directories(dir,error);
    if(error)return fail();
    languageFile=dir.parent_path()/L"language.txt";
    if(test){
        if(!testLanguage(dir.parent_path()))return fail();
    }else german=readGerman(languageFile);
    auto env=Callback<ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler>(
        [hwnd](HRESULT hr,ICoreWebView2Environment* environment){
            if(FAILED(hr)||!environment||FAILED(environment->CreateCoreWebView2Controller(hwnd,
                Callback<ICoreWebView2CreateCoreWebView2ControllerCompletedHandler>(attach).Get())))fail();
            return S_OK;
        });
    if(FAILED(CreateCoreWebView2EnvironmentWithOptions(nullptr,dir.c_str(),nullptr,env.Get())))fail();
}

LRESULT CALLBACK proc(HWND hwnd,UINT msg,WPARAM wp,LPARAM lp){
    switch(msg){
    case deliver:{
        std::unique_ptr<std::wstring> data(reinterpret_cast<std::wstring*>(lp));
        if(check && *data==L"state live" && resultCode==8)resultCode=7;
        send(*data);return 0;
    }
    case WM_GETMINMAXINFO:{
        auto limits=reinterpret_cast<MINMAXINFO*>(lp);
        limits->ptMinTrackSize={660,510};return 0;
    }
    case WM_DPICHANGED:{
        auto r=reinterpret_cast<RECT*>(lp);
        SetWindowPos(hwnd,nullptr,r->left,r->top,r->right-r->left,r->bottom-r->top,SWP_NOZORDER|SWP_NOACTIVATE);
        return 0;
    }
    case WM_SIZE:resize(hwnd);return 0;
    case WM_SETFOCUS:
        if(controller)controller->MoveFocus(COREWEBVIEW2_MOVE_FOCUS_REASON_PROGRAMMATIC);
        return 0;
    case saveFile:save(hwnd);return 0;
    case WM_TIMER:
        if(check){DestroyWindow(hwnd);return 0;}
        if(ready&&!test){KillTimer(hwnd,1);return 0;}
        [[fallthrough]];
    case failed:
        resultCode=3;
        KillTimer(hwnd,1);
        if(!test&&!check)MessageBoxW(hwnd,german
            ? L"Die Oberfläche konnte nicht starten. Bitte Microsoft Edge WebView2 Runtime und den lokalen Speicher prüfen."
            : L"The app could not start. Check the Microsoft Edge WebView2 Runtime and local storage.",
            L"LabBoard TC1",MB_ICONERROR);
        DestroyWindow(hwnd);return 0;
    case WM_CLOSE:
        if(ready&&page&&SUCCEEDED(page->PostWebMessageAsString(L"close")))return 0;
        [[fallthrough]];
    case finish:DestroyWindow(hwnd);return 0;
    case WM_DESTROY:
        target=nullptr;
        radio::shutdown();
        if(controller)controller->Close();
        page.Reset();controller.Reset();
        PostQuitMessage(resultCode);return 0;
    }
    return DefWindowProcW(hwnd,msg,wp,lp);
}
} // namespace

void radio::post(std::wstring text){
    auto hwnd=target.load();
    if(!hwnd)return;
    auto msg=std::make_unique<std::wstring>(std::move(text));
    if(PostMessageW(hwnd,deliver,0,reinterpret_cast<LPARAM>(msg.get())))msg.release();
}

int WINAPI wWinMain(HINSTANCE instance,HINSTANCE,LPWSTR cmd,int){
    test=std::wstring_view(cmd)==L"--self-test";
    demo=std::wstring_view(cmd)==L"--demo";
    check=std::wstring_view(cmd)==L"--check-ble";
    if(check)resultCode=8;
    if(FAILED(CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED)))return 4;
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    WNDCLASSW cls{};
    cls.hInstance=instance;
    cls.lpszClassName=L"LabBoardTC1Window";
    cls.lpfnWndProc=proc;
    cls.hCursor=LoadCursorW(nullptr,IDC_ARROW);
    cls.hIcon=LoadIconW(instance,MAKEINTRESOURCEW(102));
    cls.hbrBackground=static_cast<HBRUSH>(GetStockObject(BLACK_BRUSH));
    RegisterClassW(&cls);
    RECT desk{};SystemParametersInfoW(SPI_GETWORKAREA,0,&desk,0);
    int w=(std::min)(desk.right-desk.left, MulDiv(1190,GetDpiForSystem(),96)*1L);
    int h=(std::min)(desk.bottom-desk.top, MulDiv(795,GetDpiForSystem(),96)*1L);
    HWND hwnd=CreateWindowW(cls.lpszClassName,L"LabBoard TC1",WS_OVERLAPPEDWINDOW,
        desk.left+(desk.right-desk.left-w)/2,desk.top+(desk.bottom-desk.top-h)/2,w,h,
        nullptr,nullptr,instance,nullptr);
    if(!hwnd)return 5;
    target=hwnd;
    BOOL dark=TRUE;
    DwmSetWindowAttribute(hwnd,20,&dark,sizeof(dark));
    if(!test&&!check)ShowWindow(hwnd,SW_SHOWNORMAL);
    SetTimer(hwnd,1,check?120000:25000,nullptr);
    launch(hwnd);
    MSG msg{};
    while(GetMessageW(&msg,nullptr,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    CoUninitialize();
    return static_cast<int>(msg.wParam);
}
