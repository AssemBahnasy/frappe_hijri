from hijri_converter import ummalqura

from frappe_hijri import get_hijri_date_format


def extend_bootinfo(bootinfo):
	bootinfo.hijri_date_format = get_hijri_date_format()
	bootinfo.hijri_umm_al_qura = get_umm_al_qura_table()


def get_umm_al_qura_table() -> dict:
	"""Return hijri-converter's Umm al-Qura month starts, for the browser to convert as the server does.

	Read by public/js/utils/hijri_utils.js; the format is in docs/algorithms.md.
	"""
	return {
		"month_offset": ummalqura.HIJRI_OFFSET,
		"month_starts": ummalqura.MONTH_STARTS,
	}
