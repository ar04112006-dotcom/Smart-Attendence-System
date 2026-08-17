document.addEventListener("DOMContentLoaded", () => {
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach((alert) => {
    setTimeout(() => {
      const close = alert.querySelector(".btn-close");
      if (close) close.click();
    }, 4500);
  });
});
