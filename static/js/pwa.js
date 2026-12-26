(() => {
  let deferredPrompt = null;
  const installBtns = document.querySelectorAll("[data-install-app]");
  const iosModal = document.getElementById("iosInstallModal");
  const pushBanner = document.getElementById("pushPromptBanner");
  const enablePushBtn = document.getElementById("enablePushBtn");
  const dismissPushBtn = document.getElementById("dismissPushBtn");

  const isStandalone = () =>
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  const isIOS = () =>
    /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

  const setInstalledState = () => {
    installBtns.forEach((btn) => {
      btn.textContent = "APP INSTALLED";
      btn.disabled = true;
      btn.style.opacity = "0.72";
    });
  };

  if (isStandalone()) {
    setInstalledState();
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    setInstalledState();
  });

  installBtns.forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (isStandalone()) return;
      if (deferredPrompt) {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        if (outcome === "accepted") {
          setInstalledState();
        }
        deferredPrompt = null;
      } else if (isIOS() && iosModal) {
        iosModal.classList.add("is-open");
      } else {
        alert("To install Citizen International, open your browser menu and choose 'Add to Home Screen' or 'Install App'.");
      }
    });
  });

  document.querySelectorAll("[data-close-modal]").forEach((el) => {
    el.addEventListener("click", () => {
      iosModal && iosModal.classList.remove("is-open");
    });
  });

  // Register Service Worker
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch((err) => {
      console.warn("Service worker registration failed:", err);
    });
  }

  // Helper: convert VAPID base64 public key
  function urlBase64ToUint8Array(base64String) {
    const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
    const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
    const rawData = window.atob(base64);
    const outputArray = new Uint8Array(rawData.length);
    for (let i = 0; i < rawData.length; ++i) {
      outputArray[i] = rawData.charCodeAt(i);
    }
    return outputArray;
  }

  // Show optional push prompt banner after short delay if supported and not dismissed
  const canUsePush = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;
  if (
    canUsePush &&
    Notification.permission === "default" &&
    !localStorage.getItem("citizen_push_dismissed") &&
    pushBanner
  ) {
    setTimeout(() => pushBanner.classList.add("is-visible"), 4500);
  }

  if (dismissPushBtn && pushBanner) {
    dismissPushBtn.addEventListener("click", () => {
      pushBanner.classList.remove("is-visible");
      localStorage.setItem("citizen_push_dismissed", "1");
    });
  }

  if (enablePushBtn) {
    enablePushBtn.addEventListener("click", async () => {
      if (!canUsePush) return;
      try {
        const permission = await Notification.requestPermission();
        if (permission !== "granted") {
          pushBanner && pushBanner.classList.remove("is-visible");
          return;
        }
        const reg = await navigator.serviceWorker.ready;
        const keyRes = await fetch("/push/vapid-public-key/");
        const { publicKey } = await keyRes.json();
        if (!publicKey) {
          console.warn("VAPID public key is not configured on the server.");
          return;
        }
        const sub = await reg.pushManager.subscribe({
          userVisibleOnly: true,
          applicationServerKey: urlBase64ToUint8Array(publicKey),
        });
        await fetch("/push/subscribe/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(sub.toJSON()),
        });
        pushBanner && pushBanner.classList.remove("is-visible");
        localStorage.setItem("citizen_push_dismissed", "1");
        alert("Notifications enabled! You will receive new academic and admission notices from Citizen International.");
      } catch (err) {
        console.error("Push subscription failed:", err);
      }
    });
  }
})();
