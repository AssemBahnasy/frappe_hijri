# Conversion Algorithms

The browser and the server use **one calendar**: Umm al-Qura, from the `hijridate`
library (pinned `~=2.6` in `pyproject.toml`; formerly named `hijri-converter`). The browser receives the library's own table in the boot info, so a date picked in
the desk is the date the server converts and validates.

## Summary

| Algorithm | Range | Server | Browser |
|-----------|-------|--------|---------|
| Umm al-Qura table | 1343-01-01 – 1500-12-30 AH (1924-08-01 – 2077-11-16) | `hijridate` | `hijri_utils.js`, same table |
| Tabular Islamic calendar | Outside that range | Fallback in `api/hijri.py`, `utils/date_utils.py` | Fallback in `hijri_utils.js` |

## Umm al-Qura (both sides)

`hijridate.ummalqura.MONTH_STARTS` lists, for every Hijri month from 1343-01 to the
start of 1501-01, the Reduced Julian Day (RJD = JDN − 2400000) on which it begins (1,897
numbers). `HIJRI_OFFSET` (1342 × 12) is the count of months before the first entry.

| Question | How (server, `hijridate.convert`) | Browser mirror (`hijri_utils.js`) |
|---|---|---|
| Gregorian → Hijri | `Gregorian.to_hijri`: the last month start ≤ the day's RJD (`bisect`) | `gregorianToHijri`: binary search |
| Hijri → Gregorian | `Hijri.to_julian`: `month_starts[index] + day − 1` | `hijriToGregorian` |
| Month length | `Hijri.month_length`: next start − this start | `hijriMonthDays` |

**How the table reaches the browser:** `frappe_hijri.boot.get_umm_al_qura_table()` puts
`{month_offset, month_starts}` in `frappe.boot.hijri_umm_al_qura` (`extend_bootinfo`, about
11 KB of the boot response). The table is never copied into the app's code, so upgrading
`hijridate` updates both sides.

**Guarded by:** `tests/test_calendar_consistency.py` runs `hijri_utils.js` in Node with that boot
info and compares it with the server's endpoints for every day and every month of the range.
It needs Node.js (CI installs it) and is skipped without it, so a local run without Node is not
a full one.

## Tabular fallback (outside the table)

Pure arithmetic, no table. Within the table's range it differs from Umm al-Qura by up to
1–2 days, so it is used only where Umm al-Qura has no data:

| Side | Where |
|---|---|
| Server, Gregorian → Hijri | `api/hijri.py: _gregorian_to_hijri_tabular` (on `OverflowError`) |
| Server, month length | `utils/date_utils.py: _month_length` (odd months 30, even 29, month 12 is 30 in leap years) |
| Browser, all three | `hijri_utils.js: jdnToHijriTabular`, `hijriToJdnTabular`, `hijriMonthDays`. Also used if the boot info is missing |

`hijri_to_gregorian` and `get_hijri_month_length` raise "Invalid Hijri Date" outside the
table. The browser still answers there, with the tabular calendar.

**Gregorian → Hijri (Meeus)**: Gregorian → Julian Day Number, then:

```
l       = JDN − 1948440 + 10632
n       = (l − 1) ÷ 10631
l       = l − 10631n + 354
j       = ⌊(10985−l)/5316⌋ × ⌊50l/17719⌋ + ⌊l/5670⌋ × ⌊43l/15238⌋
l       = l − ⌊(30−j)/15⌋ × ⌊17719j/50⌋ − ⌊j/16⌋ × ⌊15238j/43⌋ + 29

H_year  = 30n + j − 30
H_month = ⌊24l / 709⌋
H_day   = l − ⌊709 × H_month / 24⌋
```

## Day clamping

`hijri_to_gregorian()` moves a day past the end of the Umm al-Qura month (day 30 of a 29-day
month) to the month's last day and returns `clamped: true`; the browser's
`hijriToGregorian` clamps the same way. In the desk the picker never offers
such a day and the control rejects it when typed (`ControlHijriDate.validate`, with the same
month lengths), so it only comes from another caller: a script, an API client. Show a
non-blocking alert when it happens:

```javascript
if (r.message.clamped) {
    frappe.show_alert({ message: __("Date adjusted to fit the Hijri month"), indicator: "orange" });
}
```
