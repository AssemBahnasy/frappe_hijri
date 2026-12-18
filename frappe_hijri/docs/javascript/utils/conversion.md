# Conversion and month lengths

All three take numbers or numeric strings (form values, URL parts) and give the same answers
as the server: `tests/test_calendar_consistency.py` checks every day and month of the
Umm al-Qura range. How the table works: [Conversion Algorithms](../../algorithms.md).

## `gregorianToHijri(gy, gm, gd) → {year, month, day}`

Converts a Gregorian date to Hijri. Umm al-Qura from the boot table (mirrors
`hijri_converter.convert.Gregorian.to_hijri`); tabular outside 1924-08-01 – 2077-11-16 or
without the boot info.

## `hijriToGregorian(hy, hm, hd) → {year, month, day}`

Converts a Hijri date to Gregorian. Umm al-Qura from the boot table (mirrors
`Hijri.to_julian`); tabular outside 1343–1500 AH or without the boot info. A day past the
month's end is clamped to its last day, as `api/hijri.py: hijri_to_gregorian` does.

## `today() → {year, month, day}`

Today's Hijri date. The Gregorian day comes from `frappe.datetime.nowdate()`, the day Frappe gives
a Date field's "today": the user's time zone (User record) when set, else the system's (System
Settings), which is the day the server's `frappe.utils.nowdate()` gives. Never the computer's clock.
Used by the picker's "Today" and highlight and by the `t` key.

## `hijriMonthDays(hy, hm) → number`

Days in a Hijri month (29 or 30). Within 1343–1500 AH, the Umm al-Qura length from the boot
table (mirrors `Hijri.month_length`). Outside it, the tabular calendar, as
`utils/date_utils.py: _month_length` does:

- Odd months (1, 3, 5, 7, 9, 11): 30 days
- Even months (2, 4, 6, 8, 10): 29 days
- Month 12: 30 in leap years, 29 otherwise

The picker draws this many days and `ControlHijriDate` rejects a later day.

## `isHijriLeapYear(hy) → boolean`

Tabular leap years only (used by the fallback): positions 2, 5, 7, 10, 13, 16, 18, 21, 24, 26,
29 in the 30-year cycle.
