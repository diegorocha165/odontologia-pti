const form = document.getElementById("analyze-form");
const resultSection = document.getElementById("result-section");
const resultJson = document.getElementById("result-json");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const apiUrl = document.getElementById("api-url").value.trim();
  const imageType = document.getElementById("image-type").value;
  const fileInput = document.getElementById("file-input");
  const file = fileInput.files?.[0];

  if (!file) {
    alert("Selecione um arquivo de imagem.");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  resultSection.classList.remove("hidden");
  resultJson.textContent = "Processando...";

  try {
    const endpoint = `${apiUrl}?image_type=${encodeURIComponent(imageType)}`;
    const response = await fetch(endpoint, {
      method: "POST",
      body: formData,
    });

    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "Erro ao processar requisição.");
    }

    resultJson.textContent = JSON.stringify(payload, null, 2);
  } catch (error) {
    resultJson.textContent = JSON.stringify(
      {
        error: true,
        message: error.message || "Falha inesperada.",
      },
      null,
      2
    );
  }
});
