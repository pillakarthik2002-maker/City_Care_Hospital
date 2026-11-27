document.addEventListener("DOMContentLoaded", function () {
    // 1. Set minimum selectable date/time on datetime-local inputs to "now"
    // (Server-side validation still enforces this rule reliably.)
    const dateTimeInputs = document.querySelectorAll('input[type="datetime-local"]');
    if (dateTimeInputs.length > 0) {
        const now = new Date();
        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
        const minDateTime = now.toISOString().slice(0, 16);
        dateTimeInputs.forEach(function (input) {
            input.setAttribute("min", minDateTime);
        });
    }

    // 2. Ask for confirmation before submitting destructive actions (like cancel)
    const confirmForms = document.querySelectorAll("form[data-confirm]");
    confirmForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const message = form.getAttribute("data-confirm");
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    // 3. Show a live character counter on the appointment reason field
    const reasonField = document.getElementById("id_reason");
    const counter = document.getElementById("reason-char-count");
    if (reasonField && counter) {
        const updateCount = function () {
            counter.textContent = reasonField.value.length + " / 500 characters";
        };
        reasonField.addEventListener("input", updateCount);
        updateCount();
    }
});
