const tabs = document.querySelectorAll(".tab");
const panels = document.querySelectorAll(".tab-panel");

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((item) => {
      item.classList.remove("active");
      item.setAttribute("aria-selected", "false");
    });
    panels.forEach((panel) => {
      panel.classList.remove("active");
      panel.hidden = true;
    });

    tab.classList.add("active");
    tab.setAttribute("aria-selected", "true");
    const panel = document.getElementById(tab.dataset.tab);
    panel.classList.add("active");
    panel.hidden = false;
  });
});

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = value;
  return element.innerHTML;
}

function listItems(items) {
  return `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

document.getElementById("course-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = document.getElementById("course-result");
  const course = document.getElementById("course-select").value;
  const constituency = document.getElementById("course-constituency").value.trim();
  result.innerHTML = "<p>Loading...</p>";

  try {
    const params = new URLSearchParams();
    if (constituency) params.set("constituency", constituency);
    const response = await fetch(
      `/api/course/${encodeURIComponent(course)}?${params.toString()}`
    );
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);

    result.innerHTML = `
      <article class="course-card">
        <h3>${escapeHtml(data.name)} <span class="badge">${escapeHtml(data.pathway)}</span></h3>
        <h4>Subject combinations</h4>
        ${listItems(data.subject_combinations)}
        <h4>Senior school options across C1-C4</h4>
        ${Object.entries(data.senior_schools).map(([category, schools]) =>
          `<p><strong>${escapeHtml(category)}</strong></p>
           ${listItems(schools.map((school) =>
             `${school.name} — ${school.constituency} constituency`
           ))}`
        ).join("")}
        <h4>Universities in Kenya</h4>
        ${listItems(data.kenya_universities)}
        <h4>Universities abroad</h4>
        ${listItems(data.abroad_universities)}
      </article>`;
  } catch (error) {
    result.innerHTML = `<p class="error">${escapeHtml(error.message)}</p>`;
  }
});

document.getElementById("kjsea-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = document.getElementById("kjsea-result");
  const grades = {};
  const form = event.currentTarget;

  [...form.querySelectorAll("select[name]")].forEach((select) => {
    grades[select.name] = select.value;
  });

  result.innerHTML = "<p>Calculating...</p>";
  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        grades,
        constituency: document.getElementById("kjsea-constituency").value.trim(),
        intended_course: document.getElementById("intended-course").value,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);

    const cards = data.recommendations.map((item) => `
      <article class="course-card">
        <h3>${escapeHtml(item.course)}
          <span class="badge">${escapeHtml(item.status)}</span>
        </h3>
        <p><strong>${escapeHtml(item.pathway)}</strong> · Subject strength: ${item.strength_average}/8 · Course target: ${item.target}/72</p>
        <h4>Best subject combinations for your strengths</h4>
        ${listItems(item.ranked_subject_combinations.map((choice) =>
          `${choice.combination} — strength ${choice.strength_score}/8`
        ))}
        <h4>${escapeHtml(item.senior_schools[0]?.category || data.category)} senior school options</h4>
        ${listItems(item.senior_schools.map((school) =>
          `${school.name} — ${school.constituency} constituency`
        ))}
        <h4>Universities in Kenya</h4>
        ${listItems(item.kenya_universities)}
        <h4>Universities abroad</h4>
        ${listItems(item.abroad_universities)}
      </article>
    `).join("");

    result.innerHTML = `
      <div class="summary">
        <h3>KJSEA total: ${data.total} / ${data.maximum}</h3>
        <p><strong>${escapeHtml(data.category)} category</strong> (${escapeHtml(data.category_range)} points)</p>
        ${data.intended_course
          ? `<p>Focused recommendation for <strong>${escapeHtml(data.intended_course)}</strong>.</p>`
          : ""}
        <p>Comfortable means the total meets the course target. Stretch means it is within 10 points, while Explore indicates a larger gap.</p>
      </div>
      ${cards}`;
  } catch (error) {
    result.innerHTML = `<p class="error">${escapeHtml(error.message)}</p>`;
  }
});
