// Fungsi kecil yang dipakai di banyak modul
use sha1::{Digest, Sha1};

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
/// "pemilik/repo" GitHub untuk cek update. Diisi CI lewat GITHUB_REPOSITORY saat kompilasi.
pub fn repo() -> &'static str {
    option_env!("GITHUB_REPOSITORY").unwrap_or("")
}

pub fn take(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

pub fn sha1_hex(b: &[u8]) -> String {
    let mut h = Sha1::new();
    h.update(b);
    hex::encode(h.finalize())
}

pub fn hostname_str() -> String {
    hostname::get().ok().and_then(|h| h.into_string().ok()).unwrap_or_else(|| "PC".into())
}

/// IPv4 lokal non-loopback, alamat 192.168.x.x didahulukan
pub fn ips() -> Vec<String> {
    let mut v: Vec<String> = if_addrs::get_if_addrs()
        .map(|l| {
            l.into_iter()
                .filter(|i| !i.is_loopback())
                .filter_map(|i| match i.ip() {
                    std::net::IpAddr::V4(a) => Some(a.to_string()),
                    _ => None,
                })
                .collect()
        })
        .unwrap_or_default();
    v.sort_by_key(|a| if a.starts_with("192.168") { 0 } else { 1 });
    v
}

pub fn port_free(p: u16) -> bool {
    std::net::TcpListener::bind(("0.0.0.0", p)).is_ok()
}

/// Jalankan program tanpa memunculkan jendela konsol (Windows)
#[cfg(windows)]
pub fn no_window(cmd: &mut std::process::Command) -> &mut std::process::Command {
    use std::os::windows::process::CommandExt;
    cmd.creation_flags(0x0800_0000)
}
#[cfg(not(windows))]
pub fn no_window(cmd: &mut std::process::Command) -> &mut std::process::Command {
    cmd
}

/// Buka berkas, aplikasi, atau alamat web dengan program bawaan Windows.
/// Memakai ShellExecuteW (bukan explorer.exe) supaya URL selalu dibuka di browser bawaan,
/// bukan malah membuka folder Explorer.
#[cfg(windows)]
pub fn open_target(t: &str) {
    use windows::core::{w, HSTRING};
    use windows::Win32::Foundation::HWND;
    use windows::Win32::UI::Shell::ShellExecuteW;
    use windows::Win32::UI::WindowsAndMessaging::SW_SHOWNORMAL;
    let t = t.trim().trim_matches('"');
    if t.is_empty() {
        return;
    }
    unsafe {
        let _ = ShellExecuteW(HWND::default(), w!("open"), &HSTRING::from(t), None, None, SW_SHOWNORMAL);
    }
}
#[cfg(not(windows))]
pub fn open_target(t: &str) {
    let mut c = std::process::Command::new("xdg-open");
    c.arg(t.trim());
    let _ = c.spawn();
}

pub fn now_ms() -> u128 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_millis())
        .unwrap_or(0)
}

/// Kirim GET request ke URL tanpa membuka browser (setara "GET request in background" di Stream Deck).
/// Dijalankan di thread sendiri supaya antrean tombol tidak tertahan.
pub fn http_get_bg(url: String) {
    let _ = std::thread::Builder::new().name("gatito-http".into()).spawn(move || {
        let rt = match tokio::runtime::Builder::new_current_thread().enable_all().build() {
            Ok(r) => r,
            Err(_) => return,
        };
        rt.block_on(async {
            let c = match reqwest::Client::builder()
                .timeout(std::time::Duration::from_secs(15))
                .user_agent(format!("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gatito/{}", VERSION))
                .build()
            {
                Ok(c) => c,
                Err(_) => return,
            };
            let _ = c.get(&url).send().await;
        });
    });
}
