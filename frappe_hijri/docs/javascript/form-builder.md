# JavaScript: Form Builder & Client Formatter

---

## Form Builder Patch

**File:** `public/js/form_builder_patch.js`

Frappe's Form Builder is a Vue 3 app loaded lazily. It draws a field with the component named after its type (`components/Field.vue`: `"<Fieldtype>Control"`); without a `HijriDateControl`, a Hijri Date field draws nothing and cannot be selected or moved.

### `HijriDateControl`

The same component Frappe draws Date and Datetime with, `DataControl` (`form_builder/globals.js`): the label, required mark, description and the field's edit actions, like any built-in field. A component of the app's own written as a `template` string renders nothing there, because the builder's Vue build has no template compiler.

### `patchFormBuilder(FormBuilder)`

Wraps `FormBuilder.setup_app()` to register `HijriDateControl` (as the app's `DataControl`) once the app is created.

Also pushes `"Hijri Date"` into `frappe.model.all_fieldtypes` so it appears in the "Add Field" autocomplete dialog.

### Lazy-Load Interception

`frappe.ui.FormBuilder` is `undefined` at bundle execution time. The patch uses `Object.defineProperty` to intercept its future assignment:

```javascript
Object.defineProperty(frappe.ui, "FormBuilder", {
    set(val) { formBuilderRef = val; if (val) patchFormBuilder(val); },
    get() { return formBuilderRef; },
});
```

When Frappe eventually assigns `frappe.ui.FormBuilder = ...`, the setter fires and `patchFormBuilder()` runs before any Form Builder UI is mounted.

---

## Client-Side Formatter

**File:** `public/js/formatters.js`

Registers `frappe.form.formatters.HijriDate` for read-only field rendering:

```javascript
frappe.form.formatters.HijriDate = function (value) {
    if (!value) return "";
    return frappe_hijri?.hijri?.formatHijriDate(value) ?? value;
};
```

**How Frappe resolves it:** `frappe.form.get_formatter(fieldtype)` strips spaces from the fieldtype name (`"Hijri Date"` → `"HijriDate"`) and looks up `frappe.form.formatters["HijriDate"]`.

**When it runs:** Any time a Hijri Date field is in "Read" display status — submitted documents, read-only fields, list views.

For server-rendered surfaces (print formats, email templates, REST API), the equivalent is `patch_format_value()` in `utils/formatters.py` — see [Server Utilities](../python/server-utils.md).
