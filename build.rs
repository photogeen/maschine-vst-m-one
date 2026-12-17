fn main() {
    let dir = if std::env::var("CARGO_CFG_TARGET_OS").unwrap() == "macos" {
        println!("cargo:rustc-link-lib=c++");
        "mac"
    } else {
        "engine"
    };
    println!("cargo:rerun-if-changed=target/{dir}/libmone.a");
    println!(
        "cargo:rustc-link-search=native={}/target/{dir}",
        std::env::var("CARGO_MANIFEST_DIR").unwrap()
    );
    println!("cargo:rustc-link-lib=static=mone");
}
