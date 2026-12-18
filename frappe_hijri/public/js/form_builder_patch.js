/**
 * The Form Builder draws a field with the component named after its type (Field.vue), so Hijri Date
 * gets DataControl, as Date does in form_builder/globals.js. Its Vue has no template compiler, so a
 * component of our own written as a template string would render nothing.
 */
(function () {
	function patchFormBuilder(FormBuilder) {
		const origSetupApp = FormBuilder.prototype.setup_app;
		FormBuilder.prototype.setup_app = function () {
			origSetupApp.call(this);
			const app = this.$form_builder?.$?.appContext?.app;
			if (app && !app.component("HijriDateControl")) {
				app.component("HijriDateControl", app.component("DataControl"));
			}
		};
	}

	frappe.provide("frappe.ui");

	// Register "Hijri Date" in frappe.model.all_fieldtypes so it appears
	// in the "Add Field" autocomplete dialog.
	if (
		frappe.model &&
		Array.isArray(frappe.model.all_fieldtypes) &&
		!frappe.model.all_fieldtypes.includes("Hijri Date")
	) {
		frappe.model.all_fieldtypes.push("Hijri Date");
	}

	let _FormBuilder = frappe.ui.FormBuilder;

	if (_FormBuilder) {
		patchFormBuilder(_FormBuilder);
	} else {
		Object.defineProperty(frappe.ui, "FormBuilder", {
			configurable: true,
			enumerable: true,
			get() {
				return _FormBuilder;
			},
			set(val) {
				_FormBuilder = val;
				if (val) {
					patchFormBuilder(val);
				}
			},
		});
	}
})();
