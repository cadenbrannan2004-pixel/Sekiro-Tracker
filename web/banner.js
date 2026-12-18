// Keep the image beside settings.json so a new localhost port doesn't lose it.
(() => {
  const image = document.getElementById("banner");
  const edit = document.getElementById("edit-banner");
  const controls = document.getElementById("banner-controls");
  const file = document.getElementById("banner-file");
  const remove = document.getElementById("remove-banner");
  const position = document.getElementById("position");
  const message = document.getElementById("banner-message");

  function display(present) {
    image.hidden = remove.hidden = position.parentElement.hidden = !present;
    edit.textContent = present ? "Edit banner" : "＋ Add banner";
    if (present) image.src = "/api/banner?v=" + Date.now();
    else image.removeAttribute("src");
  }

  function toggle() {
    controls.hidden = !controls.hidden;
    edit.setAttribute("aria-expanded", String(!controls.hidden));
    (controls.hidden ? edit : file).focus();
  }

  edit.onclick = document.getElementById("done-banner").onclick = toggle;
  position.value = document.documentElement.dataset.bannerPosition || "50";
  position.oninput = () => { image.style.objectPosition = '50% ' + position.value + '%'; };
  position.oninput();
  position.onchange = async () => {
    const response = await saveSetting("bannerPosition", position.value);
    if (!response?.ok) message.textContent = "Could not save position.";
  };

  async function change(upload) {
    file.disabled = remove.disabled = true;
    try {
      if (upload) {
        if (upload.size > 20 * 1024 * 1024) throw new Error("Choose an image under 20 MB.");
        const preview = new Image();
        preview.src = URL.createObjectURL(upload);
        try {
          await preview.decode();
        } catch {
          throw new Error("Could not read this image.");
        } finally {
          URL.revokeObjectURL(preview.src);
        }
      }
      const response = await fetch("/api/banner", upload ? { method: "PUT", body: upload } : { method: "DELETE" });
      if (!response.ok) throw new Error("Could not save banner. Use GIF, JPEG, PNG or WebP.");
      display(Boolean(upload));
      message.textContent = upload ? "Banner saved." : "Banner removed.";
    } catch (error) {
      message.textContent = error.message;
    } finally {
      file.value = "";
      file.disabled = remove.disabled = false;
    }
  }

  file.onchange = () => { if (file.files.length) change(file.files[0]); };
  remove.onclick = () => change(null);
  display(document.documentElement.dataset.banner === "on");
})();
