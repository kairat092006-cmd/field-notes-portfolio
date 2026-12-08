# Portfolio repository guidance

- Scope: 28 static portfolio pages, seven per locale. No forms, authentication, analytics, runtime integrations or storage.
- Read `docs/baseline.md` before changing layout, content or behavior.
- Keep user-approved facts and translations in the shared content source. Do not add student ID, email, credentials, grades, private documents or unapproved photos.
- Keep stable routes: index, education, learning, interests, projects, future, contact. Locale links preserve the current route. Navigation uses native links and works without script; slide effects must honor reduced-motion settings.
- Build with `python3 build.py`; check with `python3 tests/check_static.py`. Check 360px and desktop layouts, visible keyboard focus, all 4 language links and correct page metadata before releasing.
- Upload generated `site/` contents only, never repository metadata, docs, tests or drafts.
