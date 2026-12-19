# Translations

The app's strings are translated in gettext files, as Frappe's own apps do:

| File | Holds |
|------|-------|
| `locale/main.pot` | Every string the app's Python, JavaScript and DocType JSON pass to `_()` / `__()` |
| `locale/ar.po` | The Arabic for those strings |

Update them after adding or changing a string:

```bash
bench generate-pot-file --app frappe_hijri
bench update-po-files --app frappe_hijri --locale ar
bench compile-po-to-mo --app frappe_hijri --locale ar
```

## Rules

| Rule | Why |
|------|-----|
| Common words ("Today", "Before", "{0} to {1}") use Frappe's Arabic | The desk reads the same in every app |
| The picker's weekday headings ("Su" … "Sa") are one letter each (ح ن ث ر خ ج س) | Full names, as Frappe's datepicker uses (`datepicker_i18n.js`), overflow the picker's 35px columns |
| The six `date_format` options stay untranslated | They are format codes |
| The app corrects no Frappe translation | A `.po` holds only the app's own strings; desk-wide Arabic belongs to the project's app |
