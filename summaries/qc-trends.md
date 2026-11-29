# 📈 מגמות בקרת איכות — דפוסים חוזרים והצעות לשיפור

*מבוסס על 8 ריצות (2026-11-01 – 2026-11-25), 68 פרקים.*

## ציונים ממוצעים

| מדד | ממוצע |
|---|:---:|
| דיוק | 4.63 / 5 |
| כיסוי | 5.00 / 5 |
| שטף | 4.74 / 5 |

סיכומים: ✅ 54 · 🟡 10 · 🔴 4

---

## דפוסים חוזרים

### 1. המצאת פרטים, נתונים ודוגמאות שאינם בתקציר וייחוס ידע חיצוני למאמר  (13 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* כאשר התקציר תמציתי ואינו מפרט מנגנונים, דוגמאות או פרטי מתודולוגיה, המודל משלים פערי מידע מידע כללי או מהזיה ומייחס אותם ישירות למחברי המחקר.

*דוגמאות:*
- מוצג בהרחבה מחקר בשם 'Traumatic Memory Processing in Active Psychosis'... מחקר, חוקרים וממצאים בדויים לחלוטין
- נטען כי "במחקרים בסקירה הראו שילדים עם CMV הראו תגובה חזקה יותר לחיסון השפעת"... לא מופיע במקור
- הפרשנות הוצגה כמסקנת החוקרים במאמר במקום להיות מסומנת כידע כללי או פרשנות מחוץ למאמר

*הצעת ניסוח להוספה לפרומפט:*

```text
Stick strictly to the facts, dates, methods, examples, and statistics explicitly stated in the provided abstract: never guess unstated experimental details (such as assuming an unspecified conditioned cue was an auditory tone or that a task was performed on a computer), and never invent examples, subgroup comparisons, or background statistics. When providing clinical interpretation or broader scientific context beyond the abstract, explicitly frame it as the hosts' own clinical perspective and never attribute external claims or explanations to the study's authors or text (do not say 'the authors found/argue' or 'examples in the review include' for anything not in the abstract).
```

### 2. שיבושי הגייה, גמגומים ובליעת מילים בסינתזת הדיבור  (11 מופעים)

**⛔ מגבלה — לא ניתן לתקן בפרומפט**

*אבחנה:* מנוע ה-TTS של NotebookLM מתקשה לעיתים בפענוח עברית לא מנוקדת, בהגיית מונחים לועזיים ובהפקת רצף אקוסטי נקי ללא גמגומים או בליעת הברות.

*דוגמאות:*
- ב-09:43–09:46 המנחה הוגה 'בלוטת התרס' ו'הורמוני התרס' במקום 'התריס'
- ב-08:00 יש קפיצה/גמגום קל בהגיית המילה 'ספציפי' ('סביב אותו ילד צ... פציפי')
- בדקה 04:14 שם כתב העת Infant Mental Health Journal נהגה בטעות כ-'Infant Melted Health Journal'

*מה כן יעזור:* מגבלה מובנית של מנוע סינתזת הדיבור (TTS); ניתן לצמצם אותה רק באמצעות ניקוד ממוקד של מילים דו-משמעיות בטקסט המקור, האזנת בקרה וייצור מחדש של פרקים עם שיבוש בולט.

### 3. ייחוס שגוי של נתונים סטטיסטיים, גדלי מדגם וזמני מחקר למשתנה או להשוואה הלא נכונים  (9 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* כאשר תקציר כולל מספר מדדים, זרועות טיפול או צירי זמן, המודל מערבב ביניהם ומצמיד נתון מספרי אמיתי להשוואה, לשאלון או לתקופה הלא נכונים.

*דוגמאות:*
- הנתון -0.34 מייצג את פער היעילות של קלומיפרמין בהשוואה לפלואוקסטין [ולא של פלואוקסטין מול פלסבו]
- ההפרש של -4.9 נקודות נמדד במדד MADRS, ואילו בשאלון למילוי עצמי במחקר (QIDS-SR-16) ההפרש לעומת פלצבו היה -2.4 נקודות
- 12 החודשים היו משך תקופת הגיוס למחקר, ולא משך תקופת המעקב אחר המשתתפות

*הצעת ניסוח להוספה לפרומפט:*

```text
Before stating any statistic, p-value, sample size, or timeframe, verify its exact referent in the abstract: clearly distinguish between total study sample size and single-arm treatment group size; within-group change from baseline and between-group statistical significance; active-vs-active head-to-head effect sizes and drug-vs-placebo effect sizes; clinician-rated scales and self-report questionnaires; predictor persistence and outcome persistence; and recruitment duration, follow-up assessment timepoints, and outcome duration.
```

### 4. קטיעות דוברים, חפיפות וכפילויות עריכה באודיו  (9 מופעים)

**⛔ מגבלה — לא ניתן לתקן בפרומפט**

*אבחנה:* מנגנון הפקת הדיאלוג וחיבור מקטעי האודיו של NotebookLM מייצר קטיעות מלאכותיות לדימוי שיחה טבעית ולעיתים משכפל או קוטע בלוקים שלמים בעת תפירת השמע.

*דוגמאות:*
- כפילות עריכה חמורה בדקות 03:23–07:37: קטע שיחה שלם של כשתי דקות (03:23–05:29) חוזר על עצמו מילה במילה
- ב-01:56 המנחה מתחילה מילה ('זה נת-') ונקטעת על ידי המנחה
- קפיצה/חיתוך בעריכת האודיו סביב 05:02–05:06 במעבר למאמר על OCD: יש חפיפה קלה בין הדוברים ואחריה משפט הפתיחה של הצגת המאמר נקטע

*מה כן יעזור:* זהו באג פנימי במנוע הפקת וחיבור האודיו של NotebookLM שאינו נשלט על ידי הפרומפט; הפתרון המחייב הוא עריכת פוסט-פרודקשן לקובץ השמע (חיתוך כפילויות) או הרצה אוטומטית לזיהוי מקטעים משוכפלים בתמלול לפני הפרסום.

### 5. שיבוש ראשי תיבות וקיצורים מדעיים באנגלית  (8 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* שילוב ראשי תיבות לועזיים ייחודיים למאמר בתוך שטף הדיבור העברי גורם למודל ולמנוע הדיבור לשכל או להחליף אותיות באנגלית.

*דוגמאות:*
- המנחה מכנה את גישת הטיפול 'TVV' ובדקה 10:55 מכנה את קבוצת הטיפול 'קבוצת ה-TVI' | מקור: במקור קיצור שם ההתערבות הוא TwV
- המנחה מכנה את מודל הבידוד החברתי במאמר של Iachizzi בשם 'מודל ה-SII של בידוד חברתי' | מקור: הקיצור שלו הוא SIR, ולא SII
- בדקה 11:59 ו-12:03 ראשי התיבות DALYs נהגו כ-'D-L-A-Y-S' במקום 'D-A-L-Y-S'

*הצעת ניסוח להוספה לפרומפט:*

```text
Avoid speaking or spelling out study-specific or uncommon English acronyms and abbreviations (such as TwV, SIR, ASR, DALYs, or REM-ACEs); instead, refer to interventions, models, and metrics exclusively by their full translated Hebrew names throughout the discussion, and use only universally recognized clinical acronyms (such as ADHD, OCD, fMRI, or RCT).
```

### 6. הפרזה בסיבתיות, בעוצמת האפקט או בחומרת התוצא הקליני  (7 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* הניסיון לייצר שיחה קלינית קולחת ומעניינת מוביל להקצנה דרמטית של ממצאים מתאמיים, של אפקטים סטטיסטיים קטנים ושל הגדרות תוצא מתונות.

*דוגמאות:*
- במאמר של Thompson et al. השיעורים 4.4% לעומת 1.6% מתייחסים להסתברות לניסיון התאבדות לא-קטלני, ולא למוות מהתאבדות ('לסיים חיים')
- המחקר היה מחקר חתך... והחוקרים מדגישים במפורש שהממצאים עולים בקנה אחד עם מודלים של neuroprogression אך אינם מבססים אותם
- האפקט העקיף המתווך דרך תוסף ויטמין C היה קטן בהרבה (indirect β = 0.02)... הממצא אינו תומך בכך שתוסף ויטמין C מונע כמעט לחלוטין את השפעת הדיכאון או החרדה של האם על העובר

*הצעת ניסוח להוספה לפרומפט:*

```text
Match the exact causal caution, effect magnitude, and outcome severity of the abstract: never portray cross-sectional, observational, or between-person correlational findings as proving causality or directionality (especially when authors write 'consistent with, but do not establish' or when cross-lagged effects are non-significant); distinguish statistical mediation from moderation; keep metaphors proportional to the actual effect size (do not describe a tiny indirect effect like β = 0.02 as near-total protection); and preserve exact clinical outcome definitions (never equate non-fatal suicide attempts with suicide mortality, or non-elevated symptoms with complete remission).
```

### 7. תרגום והגדרה לא מדויקים של משתנים, אוכלוסיות ומונחים מדעיים  (7 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* בעת תרגום מושגים מדעיים וסטטיסטיים מאנגלית לעברית מדוברת, המודל מחליף מונחים מדויקים במונחים קרובים אך שגויים או מצמצם הגדרות רחבות.

*דוגמאות:*
- בתקציר כתוב כי 53.5% מהנשים הגיעו משני החמישונים המקופחים ביותר במדד החסך ('the two most deprived IMD quintiles'), כלומר חמישונים ולא עשירונים
- במקור מדווח על חציון (median) של 3 הפרעות לאדם (טווח בין-רבעוני IQR: 2 עד 5), ולא על ממוצע
- המחקר בדק שינויים אפיגנטיים במתילציה של ה-DNA (DNA methylation) בגנים הקשורים לנוירופלסטיות ודלקת, ולא מדד ישירות ביטוי של גנים (gene expression)

*הצעת ניסוח להוספה לפרומפט:*

```text
Translate statistical, biological, and demographic terms with strict precision without substituting adjacent concepts: carefully distinguish median (חציון) from mean (ממוצע), quintiles (חמישונים) from deciles (עשירונים), DNA methylation (מתילציה של ה-DNA) from gene expression (ביטוי גנים), socioeconomic status (מעמד סוציו-אקונומי) from parental income (הכנסת הורים), obstetric complications (סיבוכים מיילדותיים, covering both pregnancy and delivery) from pregnancy complications alone, developmental stage ('more advanced' = מתקדם יותר) from developmental pace ('accelerated' = מואץ), and children/adolescents from adults.
```

### 8. היפוך כיוון הקשר, המנגנון הביולוגי או הממצא המחקרי  (6 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* המודל מתבלבל בפירוש ביטויים בעלי שלילה או קוטביות הפוכה, מתאמים שליליים ושרשראות עיכוב/שפעול ביולוגיות מרובות שלבים, והופך את כיוון הממצא.

*דוגמאות:*
- בתקציר המקור נכתב הפוך – הקשר בקרב בנות נמצא עבור משיכה שאינה הטרוסקסואלית בלבד (non-exclusively heterosexual attraction)
- בתקציר נכתב כי נצפו השפעות טיפול הטרוגניות (שונות) לפי משתנים אלו [ולא 'השפעות עקביות']
- בתקציר נאמר ההפך לגבי השפעת עיכוב היוביקוויטינציה על פעילות TBK1: החלבון OTUB2 מעכב יוביקוויטינציה מסוג K63 של TBK1 ובכך מדכא את פעילות הקינאז של TBK1

*הצעת ניסוח להוספה לפרומפט:*

```text
Double-check the polarity and direction of every reported finding and mechanism: verify whether effects were heterogeneous (שונות/הטרוגניות) versus consistent (עקביות), whether adaptive versus maladaptive, and whether prefixes like 'non-exclusively heterosexual' are preserved accurately; when a variable is 'negatively associated with performance', state that higher levels of that variable correlated with lower performance (not that a negative state hurt performance); and in multi-step biological or physiological pathways (such as ubiquitination or vagal RSA suppression), verify whether inhibition of a step activates or suppresses the downstream target before formulating explanations or analogies.
```

### 9. שיבוש והגייה שגויה של שמות חוקרים  (6 מופעים)

**⛔ מגבלה — לא ניתן לתקן בפרומפט**

*אבחנה:* שמות המשפחה של החוקרים מופיעים בתקצירים באותיות לטיניות משפות מגוונות (איטלקית, סינית, טורקית, הולנדית) יחד עם ראשי תיבות של שם פרטי, ומנוע הדיבור העברי מנחש את הגייתם באופן שגוי או לא עקבי.

*דוגמאות:*
- ב-16:05 וב-16:14 המנחה קורא למחבר המאמר על חיבור לבית הספר "לואי", וב-18:10 המנחה קוראת לאותו מחבר "לאוול" / "לואל" | מקור: שם המחבר במקור הוא Loes C
- שם המשפחה של החוקר המוביל במאמר השלישי (Iachizzi) נהגה בשני מקומות כ'יאצ'יזי' | מקור: ההגייה האיטלקית התקנית של הצירוף chi היא בקול קו"ף, 'יאקיזי'
- יוחסה הסקירה השיטתית בכתב העת Infant Mental Health Journal לצוות בראשות 'אורטגה' (Ortega) | מקור: מחברי המאמר במקור הם Retiz O et al.

*מה כן יעזור:* פרומפט קבוע אינו יכול ללמד את מנוע ה-TTS כללי הגייה של שמות משפחה זרים המשתנים מדי שבוע; הפתרון היעיל הוא הוספת תעתיק עברי פונטי (רצוי מנוקד) של שם המחבר הראשון בשלב העיבוד המקדים של הטקסט לפני הזנתו ל-NotebookLM.

### 10. שיבוש מספרים ונתונים כמותיים מדויקים מתוך התקציר  (5 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* בעת המרת מספרים רב-ספרתיים או ציוני בסיס מן התקציר לטקסט מדובר בעברית, המודל מחליף ספרות סמוכות או מאחד בערך משוער נתונים שונים של שתי קבוצות.

*דוגמאות:*
- נאמר (01:50) כי נותח מידע גנטי של 1,235,665 נבדקים... במקור מספר הנבדקים הוא 1,235,695
- נאמר כי שמונת המחקרים כללו יחד 544 נשים | מקור: בתקציר המקור מצוין כי שמונת המחקרים כללו 554 נשים
- נאמר (10:38) כי השטח מתחת לעקומה (AUC) של עוצמת הכאב היה 1,100 תחת ADM... במקור חציון ה-AUC תחת ADM היה 1,110

*הצעת ניסוח להוספה לפרומפט:*

```text
Read and verify every digit of numerical figures (sample sizes, medians, hazard ratios, and baseline scores) carefully against the source abstract so digits are never swapped (e.g., 554 vs. 544, 1,110 vs. 1,100, or 1.00 vs. 0.00), and do not merge distinct baseline scores across study arms into a single approximate number; for 6- or 7-digit sample sizes (such as 1,235,695), either verify every digit accurately or state an explicitly rounded figure in Hebrew (e.g., 'מעל 1.23 מיליון נבדקים').
```

### 11. פנייה במגדר שגוי בין שני המנחים  (4 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* בעת יצירת דיאלוג עברי בין מנחה גבר למנחה אישה, המודל מאבד לעיתים את המעקב אחר מגדר בן-השיח בפניות בגוף שני.

*דוגמאות:*
- המנחה הגבר פונה למנחה בלשון זכר ('אולי תסביר לי', 02:52), והמנחה האישה פונה למנחה בלשון נקבה פעמיים ('תשמעי', 03:45; 'אז את אומרת', 10:11)
- ב-02:38 המנחה פונה אל המנחה הגבר בלשון נקבה ("עד כאן תסכימי איתי...")
- פנייה במגדר שגוי בדקה 09:23: המנחה פונה אל המנחה האישה בלשון זכר ('תסביר לי ברמה הפרקטית')

*הצעת ניסוח להוספה לפרומפט:*

```text
Maintain strict grammatical gender consistency between the two hosts in Hebrew: the male host must always speak in masculine first-person and address the female co-host in feminine second-person, while the female host must always speak in feminine first-person and address the male co-host in masculine second-person; minimize gendered second-person conversational fillers (such as 'תראה/תראי', 'תשמע/תשמעי', 'תסביר/תסבירי לי', 'תסכים/תסכימי איתי') in favor of gender-neutral transitions (such as 'בואו נסתכל על', 'נקודה חשובה היא', 'איך זה בא לידי ביטוי?').
```

### 12. שיבושים בציון שם כתב העת המלא והקראת הוראת התסריט  (3 מופעים)

**🔧 ניתן לתקן בפרומפט**

*אבחנה:* ההנחיה הקיימת לומר את 'שם כתב העת המלא' נקראת לעיתים מילולית בשידור או גורמת לניחוש שגוי של קיצורי PubMed ולאיות אותיות של כתבי עת מוכרים.

*דוגמאות:*
- בדקה 04:20 נאמרה הוראת תסריט מילולית בשידור: 'פורסם בכתב העת המלא Developmental Science'
- שם כתב העת של מחקר הלומטפרון נאמר כ-'Prime Care Companion CNS Disorders' | מקור: במקור מופיע הקיצור 'Prim Care Companion CNS Disord', ששמו המלא של כתב העת הוא The Primary Care Companion for CNS Disorders
- בדקה 14:49 שם כתב העת JAMA Pediatrics נהגה באיות האותיות J-A-M-A במקום השם המלא או ההגייה המקובלת

*הצעת ניסוח להוספה לפרומפט:*

```text
Always state the full, unabbreviated name of the journal for each study, but never read the meta-instruction word 'המלא' ('the full') out loud on air (say 'פורסם בכתב העת [Full Journal Name]', never 'פורסם בכתב העת המלא...'); when expanding PubMed/NLM journal title abbreviations, verify the exact official expansion (e.g., 'Prim' expands to 'Primary', not 'Prime'), and pronounce well-known acronymic journal titles like JAMA naturally as a word ('ג'אמה') rather than spelling out individual English letters.
```

---

> הצעות בלבד — אף שינוי לא הוחל אוטומטית. NotebookLM אינו לומד בין פרקים והפלט אינו דטרמיניסטי, ולכן שינוי פרומפט נעשה רק באישור אנושי.