// Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not.
fn clients() {
    // ruleid: kestrel-rust-tls-verify
    let insecure = reqwest::Client::builder().danger_accept_invalid_certs(true);
    // ok: kestrel-rust-tls-verify
    let checked = reqwest::Client::builder().https_only(true);
}
