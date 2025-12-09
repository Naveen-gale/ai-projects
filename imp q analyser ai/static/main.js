const form = document.getElementById("pdfForm");
const statusDiv = document.getElementById("status");
const resultPre = document.getElementById("result");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const fileInput = document.getElementById("pdfInput");
  const numInput = document.getElementById("numQuestions");

  if (!fileInput.files[0]) {
    alert("Please select a PDF file.");
    return;
  }

  const formData = new FormData();
  formData.append("pdf", fileInput.files[0]);
  if (numInput.value) {
    formData.append("num_questions", numInput.value);
  }

  statusDiv.textContent = "Analyzing PDF with AI...";
  resultPre.textContent = "";

  try {
    const res = await fetch("/api/important-questions", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();

    if (!res.ok) {
      statusDiv.textContent = "Error: " + (data.error || "Unknown error");
      return;
    }

    statusDiv.textContent = "Done!";
    resultPre.textContent = data.important_questions;
  } catch (err) {
    console.error(err);
    statusDiv.textContent = "Error calling backend.";
  }
});



document.getElementById("result").innerHTML =
  data.important_questions
    .split("\n")
    .map(q => q.trim() ? `<p>${q}</p>` : "")
    .join("");

