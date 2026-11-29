# Architecture

See the architecture diagram in the root README. The Streamlit app calls a separate FastAPI parser service over a Docker internal network. The parser accepts only PDF/TXT files, enforces size/page limits, extracts text, and returns text only. Security checks and local vendor matching run in the app container. Audit events are stored in SQLite.
