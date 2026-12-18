# JavaScript: Conversion Utilities

**File:** `public/js/utils/hijri_utils.js`
**Namespace:** `frappe_hijri.hijri` (IIFE — created first in the bundle)

No server calls, no DOM access, no side effects. The conversions read the Umm al-Qura table
from `frappe.boot.hijri_umm_al_qura` (sent by `frappe_hijri.boot.get_umm_al_qura_table`), so
they give the same answers as the server. See [Conversion Algorithms](../../algorithms.md).

| File | Functions |
|---|---|
| [conversion.md](conversion.md) | `gregorianToHijri`, `hijriToGregorian`, `today`, `hijriMonthDays`, `isHijriLeapYear` |
| [formatting.md](formatting.md) | `getDateFormat`, `formatHijriDate`, `parseHijriDate` |
| [month-names.md](month-names.md) | `getMonthName`, `getMonthNameEn`, `getMonthNameShort` |
