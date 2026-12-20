# الأمان — لايف سات

## المشكلة اللي كانت موجودة

1. **مفتاح التوقيع `keystore.b64` كان مرفوع في ريبو عام.** أي حد يقدر ينزّله، ويوقّع APK بنفس هوية التطبيق (`com.svwvdbxyhx.beinweb`)، ويوزّعه على إنه «لايف سات». التوقيع هو الشيء الوحيد اللي بيخلي أندرويد يثق إن التحديث جاي منك.
2. **كلمة سر المفتاح مكتوبة في الكود**: `storePassword "beinsports"` و `keyPassword "beinsports"` في `app/build.gradle` (وجوه ملف `playlist_manager_java.zip` كمان).
3. **الوركفلو كان بيولّد المفتاح ويكتبه في الريبو تلقائيًا**:
   ```bash
   if [ ! -f keystore.b64 ]; then keytool -genkeypair ... -storepass beinsports ... ; git add keystore.b64; git commit; git push; fi
   ```
   يعني أي حد يقدر يشغّل build ويغيّر المفتاح.
4. الوركفلو كان شغّال على **كل push** لأي branch، والـ secrets متاحة لأي branch.

## اللي اتغيّر في الريبو

| قبل | بعد |
|---|---|
| `keystore.b64` في الريبو | اتشال — المفتاح بقى في Secret اسمه `KEYSTORE_B64` |
| كلمة السر مكتوبة في `build.gradle` | بتتقري من `KEYSTORE_PASSWORD` / `KEY_PASSWORD` / `KEY_ALIAS` |
| الوركفلو بيولّد مفتاح ويـ commit | الوركفلو بيفشل برسالة واضحة لو الـ Secret مش موجود، ومش بيكتب أي حاجة في الريبو |
| build على كل branch | build على `main` + تشغيل يدوي بس |
| — | `.gitignore` بيمنع أي `*.jks` / `*.b64` / `keystore*` يتعمله commit تاني |

## خطوات لازم تعملها بنفسك (مرة واحدة)

الـ build هيفشل بعد دمج الـ PR لحد ما تعمل الخطوات دي:

1. نزّل المفتاح الحالي من الريبو (من نسخة قديمة) أو استخدم المفتاح اللي عندك على الجهاز:
   ```bash
   base64 -w0 release.jks > keystore.b64.txt
   ```
2. من GitHub: **Settings → Secrets and variables → Actions → New repository secret** وأضف:

   | الاسم | القيمة |
   |---|---|
   | `KEYSTORE_B64` | محتوى `keystore.b64.txt` كله (سطر واحد) |
   | `KEYSTORE_PASSWORD` | كلمة سر الـ keystore |
   | `KEY_PASSWORD` | كلمة سر المفتاح (لو مختلفة) |
   | `KEY_ALIAS` | `app` |

3. امسح `keystore.b64.txt` من جهازك بعد الرفع.
4. شغّل **Actions → Build → Run workflow** وتأكد إن الـ APK اتبني.

## نقطة مهمة: المفتاح الحالي مكشوف

بمجرد إن المفتاح اترفع في ريبو عام، لازم تعتبره **مكشوف** — الـ keystore مش تشفير قوي، وكلمة السر بتتخمّن. عندك اختيارين:

- **أ) تكمّل بنفس المفتاح** (أسرع، مفيش وجع للمستخدمين): حرّك المفتاح للـ Secrets وخلاص، بس اعرف إن أي حد عنده نسخة منه يقدر يوقّع APK بنفس الهوية ويوزّعه خارج الريبو.
- **ب) تدوير المفتاح** (الأنضف): ولّد keystore جديد، ارفعه في `KEYSTORE_B64`، وارفع `versionCode`. **الثمن:** أندرويد مش هيقبل تحديث فوق النسخة القديمة — كل مستخدم لازم يمسح التطبيق وينزّله من جديد.

## تنظيف تاريخ الريبو (اختياري لكن مفيد)

حذف الملف مش بيمسحه من الـ commits القديمة. لو عايز تشيله من التاريخ:

```bash
pip install git-filter-repo
git filter-repo --path keystore.b64 --invert-paths
git push --force --all
git push --force --tags
```

ده بيعيد كتابة كل الـ commits — خد نسخة احتياطية الأول، وأي fork أو clone قديم هيفضل فيه المفتاح.
