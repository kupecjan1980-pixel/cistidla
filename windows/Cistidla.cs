// Cistidla for Windows: two buttons. JAR = a light clean, SOLVINA = as much space as can be freed safely.
// Neither touches documents, photos, downloads, passwords, form data, cookies or history; a browser that is open is
// closed first when the user agrees (asked to end like at
// shutdown, never killed) and opened again with its tabs; otherwise it is left out and named. Windows.old goes only
// after its own question. Built by build.ps1 with the C# compiler that is part of every Windows (C# 5, WPF).
//   Cistidla.exe                  the window
//   Cistidla.exe /cli jar|solvina OUT   without a window, the result into the file OUT (tests; /user = no system part)
//   Cistidla.exe /system          the administrator's part of SOLVINA (started by the window; /system /old = Windows.old too)
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using Microsoft.Win32;

[assembly: AssemblyTitle("Čistidla")]
[assembly: AssemblyProduct("Čistidla")]
[assembly: AssemblyVersion("1.1.0.0")]

static class Cleaner {
    static string Env(string n) { return Environment.GetEnvironmentVariable(n) ?? ""; }
    static readonly string Local = Env("LOCALAPPDATA"), Roaming = Env("APPDATA"), Win = Env("WINDIR"), Data = Env("PROGRAMDATA");
    static readonly TimeSpan Day = TimeSpan.FromDays(1);

    static string P(params string[] p) { return Path.Combine(p); }

    // The files under root deleted (root kept, links never followed). A file in use is simply skipped.
    static long Wipe(string root, TimeSpan older, params string[] only) {
        long freed = 0;
        try {
            if (!Path.IsPathRooted(root) || !Directory.Exists(root)) return 0;
            var di = new DirectoryInfo(root);
            if ((di.Attributes & FileAttributes.ReparsePoint) != 0) return 0;
            IEnumerable<FileInfo> files = only.Length == 0 ? di.GetFiles() : only.SelectMany(o => di.GetFiles(o));
            foreach (var f in files) {
                try {
                    if (older > TimeSpan.Zero && Newest(f) > DateTime.UtcNow - older) continue;
                    long n = f.Length;
                    if ((f.Attributes & FileAttributes.ReadOnly) != 0) f.Attributes = FileAttributes.Normal;
                    f.Delete();
                    freed += n;
                } catch (Exception) { }
            }
            if (only.Length > 0) return freed;
            foreach (var d in di.GetDirectories()) {
                if ((d.Attributes & FileAttributes.ReparsePoint) != 0) continue;
                bool old = older == TimeSpan.Zero || d.CreationTimeUtc < DateTime.UtcNow - older;
                freed += Wipe(d.FullName, older);
                if (old) try { Directory.Delete(d.FullName, false); } catch (Exception) { }   // (only when empty)
            }
        } catch (Exception) { }
        return freed;
    }
    static DateTime Newest(FileInfo f) { return f.LastWriteTimeUtc > f.CreationTimeUtc ? f.LastWriteTimeUtc : f.CreationTimeUtc; }
    static string[] Dirs(string root) { try { return Directory.GetDirectories(root); } catch (Exception) { return new string[0]; } }
    static bool Running(string name) { return Process.GetProcessesByName(name).Length > 0; }

    [StructLayout(LayoutKind.Sequential)] struct BinInfo { public int Size; public long Bytes, Items; }
    [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SHQueryRecycleBin(string root, ref BinInfo info);
    [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SHEmptyRecycleBin(IntPtr h, string root, int flags);

    public static long Free() { try { return new DriveInfo(Path.GetPathRoot(Win)).AvailableFreeSpace; } catch (Exception) { return 0; } }

    public static string Clean(bool deep, bool userOnly, bool old, Action<string> say) {
        long freed = 0;
        var open = new List<string>(); var notes = new List<string>();
        say("Umývám prohlížeče…");
        var chromium = new[] {
            new[] { "Chrome", "chrome", P(Local, "Google", "Chrome", "User Data") },
            new[] { "Edge", "msedge", P(Local, "Microsoft", "Edge", "User Data") },
            new[] { "Brave", "brave", P(Local, "BraveSoftware", "Brave-Browser", "User Data") },
            new[] { "Vivaldi", "vivaldi", P(Local, "Vivaldi", "User Data") },
            new[] { "Opera", "opera", P(Local, "Opera Software") } };
        foreach (var b in chromium) {
            if (!Directory.Exists(b[2])) continue;
            if (Running(b[1])) { open.Add(b[0]); continue; }
            foreach (var p in Dirs(b[2])) {
                if (b[0] != "Opera" && !File.Exists(P(p, "Preferences"))) continue;
                foreach (var c in new[] { "Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache", "DawnWebGPUCache" }) freed += Wipe(P(p, c), TimeSpan.Zero);
                if (deep) freed += Wipe(P(p, "Service Worker", "CacheStorage"), TimeSpan.Zero);
            }
            foreach (var c in new[] { "ShaderCache", "GrShaderCache" }) freed += Wipe(P(b[2], c), TimeSpan.Zero);
        }
        var ff = P(Local, "Mozilla", "Firefox", "Profiles");
        if (Directory.Exists(ff)) {
            if (Running("firefox")) open.Add("Firefox");
            else foreach (var p in Dirs(ff)) freed += Wipe(P(p, "cache2"), TimeSpan.Zero);
        }
        say("Umývám náhledy a dočasné soubory…");
        freed += Wipe(P(Local, "Microsoft", "Windows", "Explorer"), TimeSpan.Zero, "thumbcache_*.db");
        freed += Wipe(P(Local, "Temp"), Day);
        freed += Wipe(P(Local, "CrashDumps"), TimeSpan.Zero);
        if (deep) {
            say("Drhnu odložená data programů…");
            foreach (var c in new[] { P(Local, "D3DSCache"), P(Local, "NVIDIA", "DXCache"), P(Local, "NVIDIA", "GLCache"),
                                      P(Local, "AMD", "DxCache"), P(Local, "AMD", "DxcCache"), P(Local, "AMD", "GLCache"), P(Local, "AMD", "VkCache"),
                                      P(Local, "Microsoft", "Windows", "INetCache", "IE") }) freed += Wipe(c, TimeSpan.Zero);
            if (!Running("Discord")) foreach (var c in new[] { "Cache", "Code Cache", "GPUCache" }) freed += Wipe(P(Roaming, "discord", c), TimeSpan.Zero);
            if (!Running("ms-teams")) foreach (var c in new[] { "Cache", "Code Cache", "GPUCache" })
                freed += Wipe(P(Local, "Packages", "MSTeams_8wekyb3d8bbwe", "LocalCache", "Microsoft", "MSTeams", "EBWebView", "Default", c), TimeSpan.Zero);
            if (!userOnly) {
                say("Vysypávám koš…");
                var bin = new BinInfo(); bin.Size = Marshal.SizeOf(typeof(BinInfo));
                if (SHQueryRecycleBin(null, ref bin) == 0 && bin.Items > 0 && SHEmptyRecycleBin(IntPtr.Zero, null, 7) == 0) freed += bin.Bytes;
                say("Drhnu Windows, může to trvat i 15 minut…");
                long before = Free();
                try {
                    var si = new ProcessStartInfo(Assembly.GetExecutingAssembly().Location, old ? "/system /old" : "/system");
                    si.UseShellExecute = true; si.Verb = "runas"; si.WindowStyle = ProcessWindowStyle.Hidden;
                    using (var pr = Process.Start(si)) {
                        pr.WaitForExit();
                        if (pr.ExitCode == 2) notes.Add("Windows právě pracují na aktualizaci, tu jsem nechala být.");
                    }
                    freed += Math.Max(0, Free() - before);
                } catch (Exception) { notes.Add("Systém jsem vynechala (nepotvrzeno)."); }
            }
        }
        if (open.Count > 0) notes.Add("Otevřený prohlížeč (" + string.Join(", ", open) + ") jsem vynechala. Zavřete ho a klikněte znovu.");
        return (deep ? "SOLVINA" : "JAR") + ": hotovo, uvolněno " + Human(freed) + ". Volné místo: " + Human(Free()) + "."
            + string.Concat(notes.Select(n => "  " + n));
    }

    // --- browsers: what is open, closing it the way Windows does at shutdown, opening it again with its tabs ---
    static readonly string[][] Known = { new[] { "Chrome", "chrome" }, new[] { "Edge", "msedge" }, new[] { "Brave", "brave" },
        new[] { "Vivaldi", "vivaldi" }, new[] { "Opera", "opera" }, new[] { "Firefox", "firefox" } };
    delegate bool EnumProc(IntPtr h, IntPtr l);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, System.Text.StringBuilder s, int n);
    [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint flags, uint ms, out IntPtr r);

    static List<IntPtr> Windows(string proc) {
        var ids = new HashSet<uint>(Process.GetProcessesByName(proc).Select(p => (uint)p.Id));
        var list = new List<IntPtr>();
        EnumWindows((h, l) => {
            uint pid; GetWindowThreadProcessId(h, out pid);
            if (ids.Contains(pid) && IsWindowVisible(h)) {
                var s = new System.Text.StringBuilder(64); GetClassName(h, s, 64);
                if (s.ToString().StartsWith("Chrome_WidgetWin_") || s.ToString() == "MozillaWindowClass") list.Add(h);
            }
            return true;
        }, IntPtr.Zero);
        return list;
    }
    public static string[] OpenBrowsers() { return Known.Where(b => Windows(b[1]).Count > 0).Select(b => b[0]).ToArray(); }

    static bool Gone(string proc, int seconds) {
        for (int i = 0; i < seconds * 4; i++) { if (!Running(proc)) return true; Thread.Sleep(250); }
        return !Running(proc);
    }
    // Returns what to start afterwards: exe per closed browser
    public static List<string[]> CloseBrowsers(Action<string> say) {
        var again = new List<string[]>();
        foreach (var b in Known) {
            var w = Windows(b[1]);
            if (w.Count == 0) continue;
            say("Zavírám " + b[0] + ", za chvíli ho zase otevřu…");
            string exe = null;
            foreach (var p in Process.GetProcessesByName(b[1])) try { exe = exe ?? p.MainModule.FileName; } catch (Exception) { }
            IntPtr r; var close = new IntPtr(1);      // ENDSESSION_CLOSEAPP
            foreach (var h in w) SendMessageTimeout(h, 0x11, IntPtr.Zero, close, 2, 5000, out r);   // WM_QUERYENDSESSION
            foreach (var h in w) SendMessageTimeout(h, 0x16, new IntPtr(1), close, 2, 5000, out r); // WM_ENDSESSION
            if (!Gone(b[1], 10)) {
                foreach (var h in Windows(b[1])) SendMessageTimeout(h, 0x10, IntPtr.Zero, IntPtr.Zero, 2, 5000, out r);   // WM_CLOSE
                Gone(b[1], 10);
            }
            if (exe != null && Windows(b[1]).Count == 0) again.Add(new[] { b[0], exe });
        }
        return again;
    }
    public static void Reopen(List<string[]> list, string extra) {
        foreach (var b in list) try {
            var si = new ProcessStartInfo(b[1], (b[0] == "Firefox" ? "" : "--restore-last-session ") + extra); si.UseShellExecute = false;
            Process.Start(si);
        } catch (Exception) { }
    }

    // --- Windows.old: deleted with the administrator's backup rights; a link inside (there are some to C:\Users) is
    // removed as a link and never entered ---
    static string[] OldWindows() {
        return Dirs(Path.GetPathRoot(Win)).Where(d => System.Text.RegularExpressions.Regex.IsMatch(Path.GetFileName(d), @"^Windows\.old(\.\d{3})?$", System.Text.RegularExpressions.RegexOptions.IgnoreCase)
            && (File.GetAttributes(d) & FileAttributes.ReparsePoint) == 0).ToArray();
    }
    public static bool HasOldWindows() { return OldWindows().Length > 0; }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode, Pack = 4)] struct Find {
        public uint Attr; public long C, A, W; public uint SizeHi, SizeLo, R0, R1;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string Name;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 14)] public string Short;
    }
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr FindFirstFileW(string p, out Find f);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool FindNextFileW(IntPtr h, out Find f);
    [DllImport("kernel32.dll")] static extern bool FindClose(IntPtr h);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr CreateFileW(string p, uint access, uint share, IntPtr sec, uint mode, uint flags, IntPtr t);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32.dll")] static extern IntPtr GetCurrentProcess();
    [DllImport("kernel32.dll")] static extern bool SetFileInformationByHandle(IntPtr h, int cls, ref uint flags, int size);
    [DllImport("advapi32.dll")] static extern bool OpenProcessToken(IntPtr p, uint a, out IntPtr t);
    [DllImport("advapi32.dll", CharSet = CharSet.Unicode)] static extern bool LookupPrivilegeValueW(string s, string n, out long luid);
    [StructLayout(LayoutKind.Sequential, Pack = 4)] struct Priv { public uint Count; public long Luid; public uint Attr; }
    [DllImport("advapi32.dll")] static extern bool AdjustTokenPrivileges(IntPtr t, bool off, ref Priv p, int n, IntPtr o, IntPtr r);

    static void Delete(string path) {      // (a file, an empty folder or a link, itself)
        IntPtr h = CreateFileW(path, 0x10000, 7, IntPtr.Zero, 3, 0x02200000, IntPtr.Zero);   // DELETE; BACKUP_SEMANTICS | OPEN_REPARSE_POINT
        if (h == new IntPtr(-1)) return;
        uint how = 0x13;                   // delete, POSIX, read-only too
        SetFileInformationByHandle(h, 21, ref how, 4);
        CloseHandle(h);
    }
    static void Tree(string dir) {
        Find f; IntPtr h = FindFirstFileW(dir + @"\*", out f);
        if (h != new IntPtr(-1)) {
            var all = new List<Find>();
            do { if (f.Name != "." && f.Name != "..") all.Add(f); } while (FindNextFileW(h, out f));
            FindClose(h);
            foreach (var x in all) {
                string p = dir + @"\" + x.Name;
                if ((x.Attr & 0x10) != 0 && (x.Attr & 0x400) == 0) Tree(p); else Delete(p);
            }
        }
        Delete(dir);
    }
    static void RemoveOldWindows() {
        IntPtr t;
        if (OpenProcessToken(GetCurrentProcess(), 0x28, out t)) {
            foreach (var n in new[] { "SeBackupPrivilege", "SeRestorePrivilege" }) {
                var p = new Priv { Count = 1, Attr = 2 };
                if (LookupPrivilegeValueW(null, n, out p.Luid)) AdjustTokenPrivileges(t, false, ref p, 0, IntPtr.Zero, IntPtr.Zero);
            }
            CloseHandle(t);
        }
        foreach (var d in OldWindows()) Tree(@"\\?\" + d);
    }

    static void Run(string exe, string args, int minutes = 3) {
        try {
            var si = new ProcessStartInfo(exe, args); si.UseShellExecute = false; si.CreateNoWindow = true;
            using (var p = Process.Start(si)) if (!p.WaitForExit(minutes * 60000)) p.Kill();
        } catch (Exception) { }
    }

    // An update being downloaded or installed right now (the cleanup would break into it, and then wait for it)
    static bool Updating(string download) {
        if (Running("TiWorker")) return true;
        try { return new DirectoryInfo(download).EnumerateFileSystemInfos("*", SearchOption.AllDirectories).Any(f => f.LastWriteTimeUtc > DateTime.UtcNow.AddHours(-1)); }
        catch (Exception) { return false; }
    }

    // 0 = all done, 2 = the updates were left alone
    public static int SystemPart(bool old) {
        if (old) RemoveOldWindows();
        string sys = Environment.SystemDirectory;
        Wipe(P(Win, "Temp"), Day);
        foreach (var d in new[] { "ReportArchive", "ReportQueue" }) Wipe(P(Data, "Microsoft", "Windows", "WER", d), TimeSpan.Zero);
        Wipe(P(Win, "Minidump"), TimeSpan.Zero);
        try { File.Delete(P(Win, "MEMORY.DMP")); } catch (Exception) { }
        Wipe(P(Win, "Logs", "CBS"), Day, "*.cab", "CbsPersist_*.log");
        // Downloaded updates, unless some are waiting for a restart
        bool waiting;
        using (var k = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired")) waiting = k != null;
        string download = P(Win, "SoftwareDistribution", "Download");
        if (waiting || Updating(download)) return 2;
        Run(P(sys, "net.exe"), "stop wuauserv /y");
        Wipe(download, TimeSpan.Zero);
        Run(P(sys, "net.exe"), "start wuauserv");
        Run(P(sys, "WindowsPowerShell", "v1.0", "powershell.exe"), "-NoProfile -NonInteractive -Command \"Delete-DeliveryOptimizationCache -Force\"");
        Run(P(sys, "Dism.exe"), "/Online /Cleanup-Image /StartComponentCleanup /Quiet /NoRestart", 30);
        return 0;
    }

    static string Human(long n) {
        if (n < 1000000) return (n / 1000) + " kB";
        return (n < 1000000000 ? (n / 1e6).ToString("0.0") + " MB" : (n / 1e9).ToString("0.0") + " GB").Replace(".", ",");
    }
}

class App : Application {
    static BitmapImage Img(string name) {
        var b = new BitmapImage();
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name)) {
            b.BeginInit(); b.CacheOption = BitmapCacheOption.OnLoad; b.StreamSource = s; b.EndInit();
        }
        b.Freeze();
        return b;
    }
    static Image Pic(string name, double w, double h) {
        var i = new Image { Source = Img(name), Width = w, Height = h, Stretch = Stretch.Uniform };
        RenderOptions.SetBitmapScalingMode(i, BitmapScalingMode.HighQuality);
        return i;
    }
    static T At<T>(Canvas c, T e, double x, double y) where T : UIElement { Canvas.SetLeft(e, x); Canvas.SetTop(e, y); c.Children.Add(e); return e; }

    static Button Product(string name, double w, double h, string tip) {
        var tpl = new ControlTemplate(typeof(Button)) { VisualTree = new FrameworkElementFactory(typeof(ContentPresenter)) };
        var b = new Button { Template = tpl, Content = Pic(name, w, h), Width = w, Height = h, Cursor = Cursors.Hand, ToolTip = tip, RenderTransformOrigin = new Point(.5, 1) };
        System.Windows.Automation.AutomationProperties.SetName(b, tip);
        b.MouseEnter += delegate { b.RenderTransform = new ScaleTransform(1.04, 1.04); };
        b.MouseLeave += delegate { b.RenderTransform = null; };
        b.IsEnabledChanged += delegate { b.Opacity = b.IsEnabled ? 1 : .55; };
        return b;
    }

    static MediaPlayer sound;      // (kept, or it would stop when collected)
    // SOLVINA's sound under its question: the user's own solvina.mp3 / .wav next to the app, or the scrubbing brush
    static void Play() {
        try {
            string dir = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
            string own = new[] { "solvina.mp3", "solvina.wav" }.Select(f => Path.Combine(dir, f)).FirstOrDefault(File.Exists);
            if (sound != null) { sound.Close(); sound = null; }
            if (own != null) { sound = new MediaPlayer(); sound.Open(new Uri(own)); sound.Play(); }
            else new System.Media.SoundPlayer(Assembly.GetExecutingAssembly().GetManifestResourceStream("drhnuti.wav")).Play();
        } catch (Exception) { }
    }

    static Window Build() {
        var c = new Canvas { Width = 1100, Height = 880 };
        At(c, Pic("pozadi.png", 1100, 880), 0, 0);
        var jar = At(c, Product("jar.png", 238, 420, "JAR: lehké umytí"), 165, 146);
        var sol = At(c, Product("solvina.png", 294, 420, "SOLVINA: důkladné vydrhnutí"), 669, 164);
        var status = new TextBlock { Text = "Klikněte na výrobek, kterým chcete počítač umýt.", FontSize = 17, FontWeight = FontWeights.SemiBold, TextAlignment = TextAlignment.Center,
            TextWrapping = TextWrapping.Wrap, VerticalAlignment = VerticalAlignment.Center, Foreground = new SolidColorBrush(Color.FromRgb(255, 243, 214)) };
        At(c, new Grid { Width = 1012, Height = 52, Children = { status } }, 44, 812);
        double k = Math.Min(1, (SystemParameters.WorkArea.Height - 60) / 880);
        var w = new Window { Title = "Čistidla", Icon = Img("ikona.png"), Width = 1100 * k + 16, Height = 880 * k + 39, Background = new SolidColorBrush(Color.FromRgb(185, 207, 196)),
            WindowStartupLocation = WindowStartupLocation.CenterScreen, Content = new Viewbox { Child = c } };
        bool busy = false;
        Action<bool, bool, bool> run = (deep, old, close) => {
            jar.IsEnabled = sol.IsEnabled = false; busy = true;
            new Thread(() => {
                string text;
                Action<string> say = s => w.Dispatcher.BeginInvoke((Action)(() => status.Text = s));
                var again = new List<string[]>();
                try { if (close) again = Cleaner.CloseBrowsers(say); text = Cleaner.Clean(deep, false, old, say); }
                catch (Exception e) { text = "Něco se nepovedlo: " + e.Message; }
                Cleaner.Reopen(again, "");
                w.Dispatcher.BeginInvoke((Action)(() => { status.Text = text; jar.IsEnabled = sol.IsEnabled = true; busy = false; }));
            }) { IsBackground = true }.Start();
        };
        // An open browser: what will happen is said first. Yes = close it, No = leave it out, Cancel = do nothing.
        Action<bool, bool> start = (deep, old) => {
            var open = Cleaner.OpenBrowsers();
            var a = MessageBoxResult.No;
            if (open.Length > 0) {
                a = MessageBox.Show(w, "Otevřený prohlížeč: " + string.Join(", ", open) + "\n\nAby šel umýt, Čistidla ho teď zavřou a po umytí zase otevřou i s kartami. Hesla zůstanou.\n"
                    + (open.Contains("Firefox") ? "Ve Firefoxu karty vrátíte přes Historie > Obnovit předchozí relaci.\n" : "")
                    + "Rozepsané zprávy a formuláře si nejdřív uložte nebo odešlete.\n\nAno = zavřít a umýt\nNe = nechat otevřený a umýt jen zbytek\nZrušit = nedělat nic",
                    "Čistidla", MessageBoxButton.YesNoCancel, MessageBoxImage.Information, MessageBoxResult.Yes);
                if (a == MessageBoxResult.Cancel) return;
            }
            run(deep, old, a == MessageBoxResult.Yes);
        };
        jar.Click += delegate { start(false, false); };
        Action ask = () => {
            if (MessageBox.Show(w, "Vydrhnout počítač SOLVINOU?\n\nKoš se vysype a soubory z něj už nepůjdou vrátit.\nDokumenty, fotky a hesla zůstanou.\n\nWindows se pak zeptají na povolení, klikněte na Ano.",
                "Čistidla", MessageBoxButton.YesNo, MessageBoxImage.Question, MessageBoxResult.No) != MessageBoxResult.Yes) return;
            bool old = false;
            if (Cleaner.HasOldWindows()) {
                var a = MessageBox.Show(w, "POZOR: našla jsem složku Windows.old.\n\nJe v ní předchozí verze Windows. Smazání uvolní hodně místa (často přes 10 GB), ale:\n"
                    + "•  k předchozí verzi Windows už se nepůjde vrátit,\n•  zmizí i staré dokumenty a fotky, pokud v ní ještě nějaké jsou (Windows.old\\Users).\n\nSmazané už nepůjde vrátit.\n\n"
                    + "Ano = smazat Windows.old\nNe = nechat ji a vydrhnout zbytek\nZrušit = nedělat nic", "Čistidla", MessageBoxButton.YesNoCancel, MessageBoxImage.Warning, MessageBoxResult.No);
                if (a == MessageBoxResult.Cancel) return;
                old = a == MessageBoxResult.Yes;
            }
            start(true, old);
        };
        sol.Click += delegate { Play(); ask(); };
        w.Closing += (s, e) => { if (busy) { e.Cancel = true; w.WindowState = WindowState.Minimized; } };
        return w;
    }

    [STAThread]
    static int Main(string[] a) {
        if (a.Length >= 1 && a[0] == "/system") return Cleaner.SystemPart(a.Contains("/old"));
        if (a.Length >= 3 && a[0] == "/cli") { File.WriteAllText(a[2], Cleaner.Clean(a[1] == "solvina", a.Contains("/user"), a.Contains("/old"), s => { })); return 0; }
        if (a.Length == 2 && a[0] == "/shot") {     // the window's picture into a file (tests)
            var w = Build(); var v = (FrameworkElement)w.Content; w.Content = null;
            v.Measure(new Size(1100, 880)); v.Arrange(new Rect(0, 0, 1100, 880)); v.UpdateLayout();
            var r = new RenderTargetBitmap(1100, 880, 96, 96, PixelFormats.Pbgra32); r.Render(v);
            var enc = new PngBitmapEncoder(); enc.Frames.Add(BitmapFrame.Create(r));
            using (var f = File.Create(a[1])) enc.Save(f);
            return 0;
        }
        bool first;
        using (new Mutex(true, @"Local\CistidlaSedivec", out first)) {
            if (!first) return 0;
            return new App().Run(Build());
        }
    }
}
