/**
 * Hijri ↔ Gregorian conversion in the browser.
 *
 * Uses the same Umm al-Qura calendar as the server. The table of month starts
 * comes from hijri-converter through the boot info
 * (frappe_hijri.boot.get_umm_al_qura_table), and the lookups below mirror
 * hijri_converter.convert (Gregorian.to_hijri, Hijri.to_julian,
 * Hijri.month_length), so a date picked here is the date the server converts.
 *
 * Outside the table (before 1343-01-01 AH = 1924-08-01, from 1501-01-01 AH =
 * 2077-11-17), or without the boot info, it falls back to the tabular Islamic
 * calendar, as the server does (api/hijri.py: _gregorian_to_hijri_tabular,
 * utils/date_utils.py: _month_length).
 */

window.frappe_hijri = window.frappe_hijri || {};
window.frappe_hijri.hijri = (function () {
	// Reduced Julian Day = Julian Day Number − 2400000 (hijri_converter.helpers.jdn_to_rjd)
	const RJD_OFFSET = 2400000;

	/** The Umm al-Qura table from the boot info, or null when it is missing. */
	function ummAlQura() {
		const table = frappe.boot && frappe.boot.hijri_umm_al_qura;
		return table && table.month_starts && table.month_starts.length ? table : null;
	}

	/** Index of a Hijri month in the table, or -1 outside it (Hijri._month_index). */
	function monthIndex(table, hy, hm) {
		if (hm < 1 || hm > 12) return -1;
		const index = (hy - 1) * 12 + hm - 1 - table.month_offset;
		return index >= 0 && index < table.month_starts.length - 1 ? index : -1;
	}

	/**
	 * Convert a Gregorian date to Hijri (Umm al-Qura, tabular outside its range).
	 * Mirrors hijri_converter.convert.Gregorian.to_hijri.
	 */
	function gregorianToHijri(gy, gm, gd) {
		const jd = gregorianToJdn(Number(gy), Number(gm), Number(gd));
		const table = ummAlQura();
		if (table) {
			const starts = table.month_starts;
			const rjd = jd - RJD_OFFSET;
			if (rjd >= starts[0] && rjd < starts[starts.length - 1]) {
				// The last month starting on or before rjd: bisect(month_starts, rjd) - 1
				let lo = 0;
				let hi = starts.length - 1;
				while (lo < hi) {
					const mid = (lo + hi + 1) >> 1;
					if (starts[mid] <= rjd) lo = mid;
					else hi = mid - 1;
				}
				const months = lo + table.month_offset;
				const years = Math.floor(months / 12);
				return {
					year: years + 1,
					month: months - years * 12 + 1,
					day: rjd - starts[lo] + 1,
				};
			}
		}
		return jdnToHijriTabular(jd);
	}

	/**
	 * Convert a Hijri date to Gregorian (Umm al-Qura, tabular outside its range).
	 * Mirrors hijri_converter.convert.Hijri.to_julian and to_gregorian. A day past
	 * the month's end is clamped to its last day, as api/hijri.py: hijri_to_gregorian does.
	 */
	function hijriToGregorian(hy, hm, hd) {
		hy = Number(hy);
		hm = Number(hm);
		hd = Math.min(Number(hd), hijriMonthDays(hy, hm));
		const table = ummAlQura();
		const index = table ? monthIndex(table, hy, hm) : -1;
		const jd =
			index >= 0
				? table.month_starts[index] + hd - 1 + RJD_OFFSET
				: hijriToJdnTabular(hy, hm, hd);
		return jdnToGregorian(jd);
	}

	/**
	 * Today's Hijri date, from the day Frappe gives a Date field's "today"
	 * (frappe.datetime.nowdate: the user's time zone, else the system's), not the computer's clock.
	 */
	function today() {
		const [gy, gm, gd] = frappe.datetime.nowdate().split("-").map(Number);
		return gregorianToHijri(gy, gm, gd);
	}

	/** Gregorian date → Julian Day Number (Fliegel and Van Flandern). */
	function gregorianToJdn(gy, gm, gd) {
		return (
			intPart((1461 * (gy + 4800 + intPart((gm - 14) / 12))) / 4) +
			intPart((367 * (gm - 2 - 12 * intPart((gm - 14) / 12))) / 12) -
			intPart((3 * intPart((gy + 4900 + intPart((gm - 14) / 12)) / 100)) / 4) +
			gd -
			32075
		);
	}

	/** Julian Day Number → tabular Hijri date (same as api/hijri.py: _gregorian_to_hijri_tabular). */
	function jdnToHijriTabular(jd) {
		let l = jd - 1948440 + 10632;
		let n = intPart((l - 1) / 10631);
		l = l - 10631 * n + 354;
		let j =
			intPart((10985 - l) / 5316) * intPart((50 * l) / 17719) +
			intPart(l / 5670) * intPart((43 * l) / 15238);
		l =
			l -
			intPart((30 - j) / 15) * intPart((17719 * j) / 50) -
			intPart(j / 16) * intPart((15238 * j) / 43) +
			29;
		let hm = intPart((24 * l) / 709);
		let hd = l - intPart((709 * hm) / 24);
		let hy = 30 * n + j - 30;

		return { year: hy, month: hm, day: hd };
	}

	/** Tabular Hijri date → Julian Day Number. */
	function hijriToJdnTabular(hy, hm, hd) {
		return (
			intPart((11 * hy + 3) / 30) +
			354 * hy +
			30 * hm -
			intPart((hm - 1) / 2) +
			hd +
			1948440 -
			385
		);
	}

	/** Julian Day Number → Gregorian date. */
	function jdnToGregorian(jd) {
		let l = jd + 68569;
		let n = intPart((4 * l) / 146097);
		l = l - intPart((146097 * n + 3) / 4);
		let i = intPart((4000 * (l + 1)) / 1461001);
		l = l - intPart((1461 * i) / 4) + 31;
		let j = intPart((80 * l) / 2447);
		let gd = l - intPart((2447 * j) / 80);
		l = intPart(j / 11);
		let gm = j + 2 - 12 * l;
		let gy = 100 * (n - 49) + i + l;

		return { year: gy, month: gm, day: gd };
	}

	function intPart(x) {
		return Math.trunc(x);
	}

	/**
	 * Format a Hijri date object as YYYY-MM-DD string.
	 */
	function formatHijri(h) {
		return (
			String(h.year) +
			"-" +
			String(h.month).padStart(2, "0") +
			"-" +
			String(h.day).padStart(2, "0")
		);
	}

	/**
	 * Parse a YYYY-MM-DD string into {year, month, day}.
	 */
	function parseDate(str) {
		let parts = str.split("-").map(Number);
		return { year: parts[0], month: parts[1], day: parts[2] };
	}

	/**
	 * Get the number of days in a Hijri month (29 or 30).
	 * Umm al-Qura from the table (Hijri.month_length); outside it, the tabular
	 * calendar: odd months 30 days, even months 29, month 12 30 in leap years
	 * (utils/date_utils.py: _month_length).
	 */
	function hijriMonthDays(hy, hm) {
		hy = Number(hy);
		hm = Number(hm);
		const table = ummAlQura();
		const index = table ? monthIndex(table, hy, hm) : -1;
		if (index >= 0) return table.month_starts[index + 1] - table.month_starts[index];
		if (hm === 12 && isHijriLeapYear(hy)) return 30;
		return hm % 2 === 1 ? 30 : 29;
	}

	/**
	 * Check if a Hijri year is a leap year.
	 * Leap years in the 30-year cycle: 2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29
	 */
	function isHijriLeapYear(hy) {
		return [2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29].includes(hy % 30);
	}

	/**
	 * Get Hijri month name (Arabic).
	 */
	function getMonthName(month) {
		const months = [
			"",
			"محرم",
			"صفر",
			"ربيع الأول",
			"ربيع الثاني",
			"جمادى الأولى",
			"جمادى الآخرة",
			"رجب",
			"شعبان",
			"رمضان",
			"شوال",
			"ذو القعدة",
			"ذو الحجة",
		];
		return months[month] || "";
	}

	/**
	 * Get Hijri month name (English transliteration).
	 */
	function getMonthNameEn(month) {
		const months = [
			"",
			"Muharram",
			"Safar",
			"Rabi al-Awwal",
			"Rabi al-Thani",
			"Jumada al-Ula",
			"Jumada al-Akhirah",
			"Rajab",
			"Shaban",
			"Ramadan",
			"Shawwal",
			"Dhul Qadah",
			"Dhul Hijjah",
		];
		return months[month] || "";
	}

	/**
	 * Get abbreviated Hijri month name (English) — mirrors "Jan / Feb / Mar" style.
	 * Used in the month-picker grid when the UI language is not Arabic.
	 */
	function getMonthNameShort(month) {
		const months = [
			"",
			"Muh", // Muharram
			"Saf", // Safar
			"Rab I", // Rabi al-Awwal
			"Rab II", // Rabi al-Thani
			"Jum I", // Jumada al-Ula
			"Jum II", // Jumada al-Akhirah
			"Raj", // Rajab
			"Sha", // Shaban
			"Ram", // Ramadan
			"Shaw", // Shawwal
			"Dhu Q", // Dhul Qadah
			"Dhu H", // Dhul Hijjah
		];
		return months[month] || "";
	}

	/**
	 * Get the configured Hijri date format (e.g. "dd-mm-yyyy").
	 * Falls back to "yyyy-mm-dd" if boot info is not available.
	 */
	function getDateFormat() {
		return (frappe.boot && frappe.boot.hijri_date_format) || "yyyy-mm-dd";
	}

	/**
	 * Format a system Hijri date (YYYY-MM-DD) to user display format.
	 * E.g. "1447-10-07" → "07-10-1447" when format is "dd-mm-yyyy".
	 */
	function formatHijriDate(value) {
		if (!value) return "";
		let p = value.split("-").map(Number);
		if (p.length !== 3 || isNaN(p[0])) return value;
		let yyyy = String(p[0]);
		let mm = String(p[1]).padStart(2, "0");
		let dd = String(p[2]).padStart(2, "0");
		return getDateFormat().replace("yyyy", yyyy).replace("mm", mm).replace("dd", dd);
	}

	/**
	 * Parse a user-formatted Hijri date string back to system format (YYYY-MM-DD).
	 * E.g. "07-10-1447" → "1447-10-07" when format is "dd-mm-yyyy".
	 * Returns "" if unparseable.
	 */
	function parseHijriDate(value) {
		if (!value) return "";
		let fmt = getDateFormat();
		// Determine the separator used in the format
		let sep = fmt.replace(/[a-z]/g, "").charAt(0) || "-";
		let fmtParts = fmt.split(sep);
		let valParts = value.split(sep);
		if (valParts.length !== 3) return "";
		let y, m, d;
		for (let i = 0; i < 3; i++) {
			let token = fmtParts[i];
			let num = parseInt(valParts[i], 10);
			if (isNaN(num)) return "";
			if (token === "yyyy") y = num;
			else if (token === "mm") m = num;
			else if (token === "dd") d = num;
		}
		if (!y || !m || !d) return "";
		return y + "-" + String(m).padStart(2, "0") + "-" + String(d).padStart(2, "0");
	}

	return {
		gregorianToHijri,
		hijriToGregorian,
		today,
		formatHijri,
		parseDate,
		hijriMonthDays,
		isHijriLeapYear,
		getMonthName,
		getMonthNameEn,
		getMonthNameShort,
		getDateFormat,
		formatHijriDate,
		parseHijriDate,
	};
})();
