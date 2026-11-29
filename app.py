import streamlit as st
from pathlib import Path
from services.parser_client import extract_text
from security.scanner import scan_invoice
from security.redaction import redact_sensitive
from services.summary import build_summary
from vendor.registry import VendorRegistry
from database.store import AuditStore
from voice.interface import render_voice_input

st.set_page_config(page_title="INJEXIS Voice", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.7rem; max-width: 1180px;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#101d35,#1d4160); color: white;}
.hero h1 {font-size: 2.1rem; margin-bottom: .25rem;}
.hero p {color:#d8e8f5; margin-bottom:0;}
.metric-card {padding: 1rem; border:1px solid rgba(128,128,128,.25); border-radius:14px;}
.small-muted {color: #778399; font-size:.88rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🛡️ INJEXIS Voice</h1>
<p>Voice-first invoice security assistant for small businesses.</p>
</div>
""", unsafe_allow_html=True)

BASE = Path(__file__).parent
store = AuditStore(BASE / "data" / "injexis.db")
registry = VendorRegistry(BASE / "data" / "vendors.json")

with st.sidebar:
    st.subheader("Workspace")
    page = st.radio("Navigate", ["Invoice scanner", "Vendor register", "Audit history", "About"])
    st.divider()
    st.caption("Privacy-first prototype • Local demo mode")
    st.caption("No email is sent and no payment is made.")

if page == "Invoice scanner":
    st.subheader("Check an invoice")
    st.write("Upload an invoice, or use voice input to describe what you want to check.")
    voice_text = render_voice_input()
    if voice_text:
        st.info(f"Voice command: {voice_text}")
    uploaded = st.file_uploader("Upload invoice (PDF or TXT)", type=["pdf", "txt"])
    if uploaded:
        if uploaded.size > 8 * 1024 * 1024:
            st.error("File is larger than the 8 MB demo limit.")
            st.stop()
        if st.button("Scan invoice", type="primary"):
            with st.spinner("Extracting text in the restricted parser service..."):
                try:
                    extracted = extract_text(uploaded.name, uploaded.getvalue())
                except Exception as exc:
                    st.error(f"Parser unavailable: {exc}")
                    st.stop()
            if not extracted.strip():
                st.error("No readable text was extracted. Try a text-based PDF or TXT file.")
                st.stop()
            result = scan_invoice(extracted, uploaded.name, registry)
            st.session_state["last_scan"] = {
                "filename": uploaded.name, "text": extracted, "result": result
            }
            store.add_event(uploaded.name, result["risk_score"], result["risk_level"],
                            result["findings"], "scanned")
    last = st.session_state.get("last_scan")
    if last:
        result = last["result"]
        st.divider()
        st.subheader("Security assessment")
        c1, c2, c3 = st.columns(3)
        c1.metric("Risk score", f'{result["risk_score"]}/100')
        c2.metric("Risk level", result["risk_level"])
        c3.metric("Vendor status", result["vendor_status"])
        if result["risk_level"] == "High":
            st.error("Review required. Do not rely on this prototype as the only security control.")
        elif result["risk_level"] == "Medium":
            st.warning("Some indicators need human review.")
        else:
            st.success("No high-risk indicators were found by the configured checks.")
        st.markdown("#### Findings")
        if result["findings"]:
            for finding in result["findings"]:
                st.write(f"• {finding}")
        else:
            st.write("No configured warning patterns were detected.")
        st.markdown("#### Vendor decision")
        vendor_name = result["vendor_name"] or "Unknown vendor"
        st.write(f"Detected vendor: **{vendor_name}**")
        if result["vendor_status"] == "Unknown" and vendor_name != "Unknown vendor":
            left, right = st.columns(2)
            with left:
                if st.button("Allow vendor for future matching"):
                    registry.allow(vendor_name)
                    st.session_state[f"reviewed_{last['filename']}"] = True
                    store.add_event(last["filename"], result["risk_score"], result["risk_level"],
                                    ["User allowed vendor identity and reviewed this invoice"], "vendor_allowed")
                    st.success("Vendor identity saved locally. Human review recorded.")
            with right:
                if st.button("Deny vendor"):
                    st.session_state[f"denied_{last['filename']}"] = True
                    store.add_event(last["filename"], result["risk_score"], result["risk_level"],
                                    ["User denied vendor"], "vendor_denied")
                    st.warning("Vendor was denied. No new vendor record was saved.")
        reviewed_key = f"reviewed_{last['filename']}"
        denied_key = f"denied_{last['filename']}"
        needs_review = result["risk_level"] != "Low" or result["vendor_status"] != "Approved"
        if st.session_state.get(denied_key):
            st.error("This vendor was denied. Summary generation is blocked for this invoice.")
        elif needs_review and not st.session_state.get(reviewed_key):
            st.warning("This invoice has not passed the review gate. Review the findings and vendor identity before continuing.")
            if st.button("I reviewed this invoice — continue to summary"):
                st.session_state[reviewed_key] = True
                store.add_event(last["filename"], result["risk_score"], result["risk_level"],
                                ["Human reviewer approved continuation"], "human_review_approved")
                st.rerun()
        else:
            st.markdown("#### Invoice summary")
            safe_text = redact_sensitive(last["text"])
            summary = build_summary(safe_text)
            st.write(summary)
            st.caption("Demo summary is generated locally from extracted text. This is not an AI security verdict.")
            st.download_button("Download security report", data=(
                f"INJEXIS VOICE SECURITY REPORT\nFile: {last['filename']}\n"
                f"Risk: {result['risk_score']}/100 ({result['risk_level']})\n"
                f"Vendor: {vendor_name} ({result['vendor_status']})\n\n"
                + "\n".join(result["findings"]) + "\n\nSUMMARY\n" + summary
            ), file_name="injexis-security-report.txt", mime="text/plain")

elif page == "Vendor register":
    st.subheader("Approved vendor identities")
    st.write("This local register matches vendor names only. It does not verify bank accounts, tax IDs or legal identity.")
    vendors = registry.list_vendors()
    if vendors:
        for vendor in vendors:
            st.write(f"✓ {vendor}")
    else:
        st.info("No vendors have been approved yet.")
    new_vendor = st.text_input("Add an approved vendor identity")
    if st.button("Save vendor") and new_vendor.strip():
        registry.allow(new_vendor.strip())
        st.success("Vendor identity saved.")

elif page == "Audit history":
    st.subheader("Local audit history")
    events = store.list_events()
    if not events:
        st.info("No scans have been recorded.")
    else:
        st.dataframe(events, use_container_width=True, hide_index=True)

else:
    st.subheader("About INJEXIS Voice")
    st.write("""
    INJEXIS Voice is a prototype that combines voice interaction with invoice
    security checks for small businesses. It extracts text, flags suspicious
    patterns, checks a local vendor identity register, redacts selected sensitive
    values, and creates a human-review report.
    """)
    st.warning("This is a decision-support prototype, not a guarantee that an invoice is safe.")
    st.markdown("**Safety boundaries**")
    st.write("- Files are treated as untrusted data and are not executed.")
    st.write("- The parser service has no external network access.")
    st.write("- No email is sent and no payment is initiated.")
    st.write("- Unknown or suspicious invoices require human review.")
