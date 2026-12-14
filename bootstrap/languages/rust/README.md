# Rust / Wasm 品質規約（条件付き）

Rust は Go が標準の環境で Wasm、配布・性能等に明確な理由がある場合に採用。mise から toolchain/Cargo/rustfmt/Clippy、必要な target や Wasm tooling を固定。Cargo.lock の扱いは配布形態の慣例に合わせる。rustfmt、cargo check、Clippy、cargo test を基本に警告ゼロ（適切な `-D warnings` 等）。全 pedantic/nursery を無条件に強制せず、unsafe の必要性・安全性説明、panic/unwrap/expect の正当性、エラー処理、不要 clone、並行性、境界 validation を重視する。

Wasm を採用する場合は browser/host ABI、メモリ、serialization、JS 境界、build/生成物、ブラウザ内実行のテストを設計。通常 native test だけで Wasm 挙動を保証したとしない。言語別の coverage 計測と例外は採用時に具体化し、検査を通すための緩和をしない。GUI 用 Rust stack は未定。参考：[Rust](https://doc.rust-lang.org/)、[Clippy](https://doc.rust-lang.org/clippy/)。
