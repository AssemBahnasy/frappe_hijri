# Formatting and parsing

Dates are stored as `YYYY-MM-DD` and shown in the format set in Hijri Settings
([Configuration](../../configuration.md)).

## `getDateFormat() → string`

Returns `frappe.boot.hijri_date_format` (set by `extend_bootinfo`). Falls back to `"dd-mm-yyyy"`, the Hijri Settings `date_format` default, when boot info is missing.

## `formatHijriDate(value) → string`

Converts a stored system-format date to the user's display format.

```javascript
frappe_hijri.hijri.formatHijriDate("1446-10-07")
// "07-10-1446"  (when format is "dd-mm-yyyy")
// "07/10/1446"  (when format is "dd/mm/yyyy")
```

Replaces `yyyy`, `mm`, `dd` tokens in the format string with zero-padded values from the input.

## `parseHijriDate(value) → string`

Converts a user-formatted date back to system format. Returns `""` if unparseable.

```javascript
frappe_hijri.hijri.parseHijriDate("07-10-1446")  // "1446-10-07"
```

Detects the separator from `getDateFormat()`, then maps positional tokens to parts of the input.
