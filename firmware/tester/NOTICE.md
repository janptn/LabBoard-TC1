# LabBoard-TC1 · StockSPI

English · [Deutsch](NOTICE.de.md)

**Modified firmware · 2026-12-29 · EUPL-1.2**

LabBoard-TC1 is a modified version of the CompuKit v0.2 port for the blue LGT8F328P board. The changes dated December 29, 2026 cover measurement output on PE0, a startup delay for programming access, display initialization, clearing changed lines and unit selection for capacitance and resistance.

## Authors and sources

- Component Tester, m-Firmware 1.57m, © 2012–2026 Markus Reschke. Based on work by Markus Frejek and Karl-Heinz Kübbeler.
- LGT8F328P port of m-Firmware 1.42m, © 2021 Arnaud Durand. This port contributed parts of the clock startup, EEPROM emulation and timing code.
- TC1 port for the LGT8F328P, TC1 user interface and Dutch translation by CompuKit, September 2026. Russian translation by indman@EEVblog.
- [Original CompuKit project and source revision](https://github.com/compukit007/CompuKit-TC1-m157/tree/472a338b8db92f9738ce3bc644582aee563e1c2b) and [original license notices](https://github.com/compukit007/CompuKit-TC1-m157/blob/472a338b8db92f9738ce3bc644582aee563e1c2b/README.md#credits-and-license).
- Register definitions cross-checked against the [LGT8F core](https://github.com/dbuezas/lgt8fx/blob/0a84e83102c9dc3d2d8483643bcdfe4b2d131f88/lgt8f/cores/lgt8f/lgtx8p.h).

## License and source code

The [European Union Public Licence v1.2](LICENSE) applies to the tester firmware and the modifications in this directory. The unmodified source archive retains all original notices. The firmware package includes that archive, the changes in `patches/`, the build script, the license text and notices for the runtime libraries. When needed, the repository’s [build script](build.py) downloads the original archive from the URL specified in the script.

This firmware is provided for DIY builds without warranty. See the license for the full terms, including the provisions on liability. All trademarks and product names belong to their respective owners.
