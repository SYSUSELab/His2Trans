// 在子进程中运行 C2Rust 翻译的 ht 入口，以记录进程退出状态。

#[test]
fn test_main_smoke() {
    const CHILD: &str = "C2R_HT_SMOKE_CHILD";
    const STARTED: &str = "Running translated ht entry point";
    if std::env::var_os(CHILD).is_some() {
        eprintln!("{STARTED}");
        crate::src_ht::main();
        return;
    }

    let test_name = module_path!().split_once("::").unwrap().1;
    let output = std::process::Command::new(std::env::current_exe().unwrap())
        .args(["--exact", &format!("{test_name}::test_main_smoke"), "--nocapture"])
        .env(CHILD, "1")
        .output()
        .unwrap();
    assert!(output.status.success(), "{:?}", output);
    assert!(String::from_utf8_lossy(&output.stderr).contains(STARTED));
}
