# bein-webview

https://am7866434-rgb.github.io/bein-webview/

## البناء

الـ build بيتم من GitHub Actions. محتاج Secrets دي قبل أول build:
`KEYSTORE_B64` · `KEYSTORE_PASSWORD` · `KEY_PASSWORD` · `KEY_ALIAS`

التفاصيل وخطوات الأمان في [SECURITY.md](SECURITY.md).

مفتاح التوقيع ممنوع يترفع في الريبو — `.gitignore` بيمنع أي `*.jks` / `*.b64`.
