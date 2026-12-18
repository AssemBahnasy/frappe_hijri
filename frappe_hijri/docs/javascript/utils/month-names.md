# Month names

The picker shows Arabic names when the user's language is Arabic, English otherwise.

| Function | Returns |
|---|---|
| `getMonthName(month)` | Arabic name, used in the day view and month grid in Arabic |
| `getMonthNameEn(month)` | English transliteration, used in the day view header |
| `getMonthNameShort(month)` | Short English name, used in the month grid |

`month` is 1–12; any other value returns `""`.

| Month | Arabic | English | Short |
|-------|--------|---------|-------|
| 1 | محرم | Muharram | Muh |
| 2 | صفر | Safar | Saf |
| 3 | ربيع الأول | Rabi al-Awwal | Rab I |
| 4 | ربيع الثاني | Rabi al-Thani | Rab II |
| 5 | جمادى الأولى | Jumada al-Ula | Jum I |
| 6 | جمادى الآخرة | Jumada al-Akhirah | Jum II |
| 7 | رجب | Rajab | Raj |
| 8 | شعبان | Shaban | Sha |
| 9 | رمضان | Ramadan | Ram |
| 10 | شوال | Shawwal | Shaw |
| 11 | ذو القعدة | Dhul Qadah | Dhu Q |
| 12 | ذو الحجة | Dhul Hijjah | Dhu H |
