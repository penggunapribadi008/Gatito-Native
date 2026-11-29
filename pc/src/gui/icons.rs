// Katalog ikon tombol. Data (path SVG grid 24x24) dibuat oleh tools/gen_icons.py ke assets/icons.json.
// Path hanya memakai perintah M, L, C, Z (huruf besar), jadi parser-nya kecil.
use super::*;
use std::sync::OnceLock;

pub struct Catalog {
    /// (nama kategori, [(id, nama)])
    pub cats: Vec<(String, Vec<(String, String)>)>,
    paths: HashMap<String, Vec<(Vec<[f32; 2]>, bool)>>,
    defaults: HashMap<String, String>,
}

/// Ubah path "M.. L.. C.. Z" menjadi deretan garis (kurva dipecah jadi 12 ruas). Bool = tertutup.
pub fn parse_path(d: &str) -> Vec<(Vec<[f32; 2]>, bool)> {
    let mut out: Vec<(Vec<[f32; 2]>, bool)> = vec![];
    let mut cur: Vec<[f32; 2]> = vec![];
    let mut cmd = 'M';
    let mut nums: Vec<f32> = vec![];
    let flush = |cmd: char, nums: &mut Vec<f32>, cur: &mut Vec<[f32; 2]>, out: &mut Vec<(Vec<[f32; 2]>, bool)>| {
        match cmd {
            'M' => {
                if cur.len() > 1 {
                    out.push((std::mem::take(cur), false));
                } else {
                    cur.clear();
                }
                if nums.len() >= 2 {
                    cur.push([nums[0], nums[1]]);
                }
            }
            'L' => {
                if nums.len() >= 2 {
                    cur.push([nums[0], nums[1]]);
                }
            }
            'C' => {
                if nums.len() >= 6 {
                    if let Some(&p0) = cur.last() {
                        let (p1, p2, p3) = ([nums[0], nums[1]], [nums[2], nums[3]], [nums[4], nums[5]]);
                        for i in 1..=12 {
                            let t = i as f32 / 12.0;
                            let u = 1.0 - t;
                            let b = |a: usize| u * u * u * p0[a] + 3.0 * u * u * t * p1[a] + 3.0 * u * t * t * p2[a] + t * t * t * p3[a];
                            cur.push([b(0), b(1)]);
                        }
                    }
                }
            }
            _ => {}
        }
        nums.clear();
    };
    let mut tok = String::new();
    let chars: Vec<char> = d.chars().chain(std::iter::once(' ')).collect();
    for c in chars {
        let is_cmd = matches!(c, 'M' | 'L' | 'C' | 'Z');
        if c.is_whitespace() || is_cmd {
            if !tok.is_empty() {
                if let Ok(v) = tok.parse::<f32>() {
                    nums.push(v);
                }
                tok.clear();
                let need = match cmd {
                    'M' | 'L' => 2,
                    'C' => 6,
                    _ => usize::MAX,
                };
                if nums.len() == need {
                    flush(cmd, &mut nums, &mut cur, &mut out);
                    if cmd == 'M' {
                        cmd = 'L';
                    }
                }
            }
            if is_cmd {
                if c == 'Z' {
                    if cur.len() > 1 {
                        out.push((std::mem::take(&mut cur), true));
                    }
                } else {
                    cmd = c;
                }
            }
        } else {
            tok.push(c);
        }
    }
    if cur.len() > 1 {
        out.push((cur, false));
    }
    out
}

pub fn cat() -> &'static Catalog {
    static C: OnceLock<Catalog> = OnceLock::new();
    C.get_or_init(|| {
        let v: Value = serde_json::from_str(include_str!("../../assets/icons.json")).unwrap_or(json!({}));
        let mut cats = vec![];
        for c in v["cats"].as_array().cloned().unwrap_or_default() {
            let items = c["items"].as_array().cloned().unwrap_or_default();
            cats.push((
                c["name"].as_str().unwrap_or("").to_string(),
                items.iter().map(|i| (i["id"].as_str().unwrap_or("").to_string(), i["name"].as_str().unwrap_or("").to_string())).collect(),
            ));
        }
        let mut paths = HashMap::new();
        if let Some(m) = v["icons"].as_object() {
            for (k, d) in m {
                paths.insert(k.clone(), parse_path(d.as_str().unwrap_or("")));
            }
        }
        let mut defaults = HashMap::new();
        if let Some(m) = v["defaults"].as_object() {
            for (k, d) in m {
                defaults.insert(k.clone(), d.as_str().unwrap_or("").to_string());
            }
        }
        Catalog { cats, paths, defaults }
    })
}

/// Ikon yang tampil di tombol. Multimedia selalu memakai ikonnya sendiri dan tidak bisa diganti.
/// "icon" kosong = ikon bawaan aksi, "none" = tanpa ikon.
pub fn icon_for(k: &KeyObj) -> Option<String> {
    let action = sget(k, "action");
    let c = cat();
    let def = |key: &str| c.defaults.get(key).cloned();
    if action == "media" {
        return def(&format!("media:{}", sget(k, "key")));
    }
    let ic = sget(k, "icon");
    if ic == "none" {
        return None;
    }
    if !ic.is_empty() && c.paths.contains_key(&ic) {
        return Some(ic);
    }
    if action == "nav" {
        return def(&format!("nav:{}", sget(k, "to")));
    }
    def(&action)
}

/// Gambar ikon `id` di tengah `center` dengan lebar `size` (px)
pub fn paint(p: &Painter, center: Pos2, size: f32, id: &str, color: Color32) {
    let Some(shapes) = cat().paths.get(id) else { return };
    let s = size / 24.0;
    let o = center - vec2(12.0 * s, 12.0 * s);
    let st = Stroke::new((2.0 * s).max(1.2), color);
    for (pts, closed) in shapes {
        let v: Vec<Pos2> = pts.iter().map(|q| o + vec2(q[0] * s, q[1] * s)).collect();
        if *closed {
            p.add(Shape::closed_line(v, st));
        } else {
            p.add(Shape::line(v, st));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn parses_basic_shapes() {
        let r = parse_path("M2 2 L10 2 L10 10 Z M0 0 C0 4 4 4 4 0");
        assert_eq!(r.len(), 2);
        assert!(r[0].1 && r[0].0.len() == 3);
        assert!(!r[1].1 && r[1].0.len() == 13);
    }
}
