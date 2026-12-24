use latticequest::{daily, lookup, mosca, puzzle, scan, Puzzle, SPEC};
use std::io::{BufRead, Write};
use std::path::Path;
use std::process::ExitCode;
use std::time::{SystemTime, UNIX_EPOCH};

const HELP: &str = "
  latticequest play [level 0-5]        find the hidden lattice point
  latticequest daily                   today's puzzle (UTC date), the same in every language
  latticequest scan <path>             list lines naming algorithms due for replacement
  latticequest check <algorithm>       is this algorithm staying or going?
  latticequest mosca <secret> <move> <threat>   years; should you act now?
";

fn play(p: &Puzzle) {
    println!("Find the lattice point nearest the target ({},{}).", p.target[0], p.target[1]);
    let [a, b] = p.basis;
    println!("Step A = ({},{})   Step B = ({},{})", a[0], a[1], b[0], b[1]);
    println!("Type how many of each to take, such as: 2 -1. Type q to give up.");
    let mut tries = 0;
    let prompt = || {
        print!("> ");
        let _ = std::io::stdout().flush();
    };
    prompt();
    for line in std::io::stdin().lock().lines().map_while(Result::ok) {
        if line.trim() == "q" {
            break;
        }
        let n: Vec<i32> = line.split(|c: char| c == ',' || c.is_whitespace()).filter(|s| !s.is_empty()).filter_map(|s| s.parse().ok()).collect();
        if let [a, b] = n[..] {
            tries += 1;
            let w = p.walk(a.into(), b.into());
            if w.solved {
                println!("Solved. Tries: {tries}.");
                return;
            }
            println!("You are at ({},{}), squared distance {}.", w.at[0], w.at[1], w.distance2);
        } else {
            println!("Two whole numbers, please, such as: 2 -1");
        }
        prompt();
    }
    println!("The answer was {} {}.", p.solution[0], p.solution[1]);
}

fn scan_path(path: &Path, top: bool, count: &mut usize) -> std::io::Result<()> {
    const SKIP: [&str; 7] = ["node_modules", ".git", "target", "vendor", "dist", ".venv", "__pycache__"];
    let meta = if top { std::fs::metadata(path)? } else { std::fs::symlink_metadata(path)? };
    if meta.is_dir() {
        if !top && path.file_name().is_some_and(|n| SKIP.iter().any(|s| n == *s)) {
            return Ok(());
        }
        for e in std::fs::read_dir(path)?.flatten() {
            let _ = scan_path(&e.path(), false, count);
        }
    } else if meta.is_file() && (top || meta.len() <= 1_000_000) {
        let data = std::fs::read(path)?;
        if !data.contains(&0) {
            for h in scan(&String::from_utf8_lossy(&data)) {
                *count += 1;
                println!("{}:{}: {} -> {}", path.display(), h.line, h.rule, h.use_instead);
            }
        }
    }
    Ok(())
}

/// Days since 1970 to a civil date (Howard Hinnant's algorithm).
fn iso_date(days: i64) -> String {
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let (d, m) = (doy - (153 * mp + 2) / 5 + 1, if mp < 10 { mp + 3 } else { mp - 9 });
    format!("{:04}-{m:02}-{d:02}", yoe + era * 400 + i64::from(m <= 2))
}

fn run(args: &[String]) -> Result<u8, String> {
    let now = SystemTime::now().duration_since(UNIX_EPOCH).map_err(|e| e.to_string())?;
    let rest = args.get(1..).unwrap_or(&[]);
    match (args.first().map(String::as_str).unwrap_or(""), rest) {
        ("play", _) => {
            let level = rest.first().map_or(Ok(1), |l| l.parse()).map_err(|_| "level must be 0 to 5")?;
            play(&puzzle(now.subsec_nanos() ^ now.as_secs() as u32, level).ok_or("level must be 0 to 5")?);
        }
        ("daily", _) => play(&daily(&iso_date((now.as_secs() / 86_400) as i64)).ok_or("bad date")?),
        ("scan", [path, ..]) => {
            let mut n = 0;
            scan_path(Path::new(path), true, &mut n).map_err(|e| format!("{path}: {e}"))?;
            println!("Lines to review: {n}. This matches text; confirm each one before changing it.");
            return Ok(u8::from(n > 0));
        }
        ("check", [_, ..]) => {
            let a = lookup(&rest.join(" ")).ok_or("unknown algorithm")?;
            println!("{}: {}. {}\nUse: {}", a.name, a.verdict, a.why, a.use_instead);
        }
        ("mosca", [a, b, c]) => {
            let f = |s: &String| s.parse::<f64>().map_err(|e| e.to_string());
            let gap = mosca(f(a)?, f(b)?, f(c)?);
            if gap > 0.0 {
                println!("Act now: exposed for {gap} years.");
            } else {
                println!("Not yet exposed: {} years to spare.", -gap);
            }
        }
        (cmd, _) => {
            println!("Lattice Quest {}\n{HELP}", SPEC.version);
            return Ok(if ["", "help", "-h", "--help"].contains(&cmd) { 0 } else { 2 });
        }
    }
    Ok(0)
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match run(&args) {
        Ok(c) => ExitCode::from(c),
        Err(e) => {
            eprintln!("{e}");
            ExitCode::from(2)
        }
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn dates() {
        assert_eq!(super::iso_date(0), "1970-01-01");
        assert_eq!(super::iso_date(19_782), "2024-02-29");
        assert_eq!(super::iso_date(20_811), "2026-12-24");
    }
}
