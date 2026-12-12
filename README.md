# Čistidla

Úklid počítače dvěma tlačítky, ve stylu etiket ze sedmdesátých let. Pro Windows 10 a 11 i pro Linux.

![Čistidla](docs/cistidla.png)

- **JAR**, lehké umytí: smaže dočasné soubory, náhledy obrázků a mezipaměť prohlížečů.
- **SOLVINA**, důkladné vydrhnutí: totéž a navíc vysype koš a smaže staré aktualizace, záznamy a mezipaměť programů. Ve Windows po dotazu i složku `Windows.old`.

Hesla, vyplňování formulářů, přihlášení na weby, historie, dokumenty, fotky a stažené soubory zůstanou vždy.
Je-li otevřený prohlížeč, Čistidla se zeptají, zavřou ho a po umytí zase otevřou i s kartami (u Firefoxu přes Historie → Obnovit předchozí relaci).

## Instalace

**Windows:** stáhněte [cistidla-windows.zip](https://github.com/kupecjan1980-pixel/cistidla/releases/latest/download/cistidla-windows.zip), rozbalte a dvakrát klikněte na `INSTALL-CISTIDLA-WINDOWS.bat`.
Program není podepsaný, Windows se proto mohou zeptat, jestli ho opravdu chcete spustit. Odinstalace: Nastavení → Aplikace.

**Linux** (potřebuje Python a GTK 4.10 nebo novější):

```bash
curl -fsSL https://raw.githubusercontent.com/kupecjan1980-pixel/cistidla/main/get.sh | bash
```

## Vlastní zvuk

Při otázce SOLVINY zní rejžák. Dáte-li vedle programu soubor `solvina.mp3` (`%LOCALAPPDATA%\Cistidla`, v Linuxu `~/.local/share/cistidla`), zazní místo něj.

## Sestavení

- obrázky: `uv run --with pillow python art/art.py`, pak `magick img/ikona.png -resize 512x512 img/ikona-512.png`
- Windows: do jedné složky `windows/*` a `img/{pozadi-win,jar,solvina,ikona-512}.png`, `img/cistidla.ico`, `img/drhnuti.wav`, a spustit `build.ps1` (stačí překladač, který je ve Windows)

## Poznámka

Soukromý žertovný projekt. Nemá nic společného s výrobci přípravků Jar a Solvina; etikety jsou vlastní kresby, názvy patří jejich majitelům.
Písma Anton, Oswald a Lobster jsou pod licencí SIL Open Font License (viz `art/`).
