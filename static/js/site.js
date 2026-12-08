document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".alert").forEach((alert) => {
    window.setTimeout(() => {
      if (window.bootstrap && alert.classList.contains("show")) {
        window.bootstrap.Alert.getOrCreateInstance(alert).close();
      }
    }, 6500);
  });
});
