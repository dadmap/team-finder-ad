<script>
  document.addEventListener("DOMContentLoaded", () => {
    const isFavoritesPage = document.body.dataset.page === "favorites";
    document.querySelectorAll(".project-fav-icon").forEach(button => {
      button.addEventListener("click", async (event) => {
        event.preventDefault();
        if (button.disabled) return;
        button.disabled = true;
        try {
          const response = await fetch(`/projects/${button.dataset.projectId}/toggle-favorite/`, {
            method: "POST",
            headers: {"X-CSRFToken": window.getCookie("csrftoken")}
          });
          if (!response.ok || response.redirected) throw new Error("Ошибка запроса");
          const data = await response.json();
          if (data.status !== "ok") throw new Error("Ошибка ответа");
          button.classList.toggle("favorite", data.favorited);
          button.classList.toggle("not-favorite", !data.favorited);
          button.dataset.fav = String(data.favorited);
          button.setAttribute("aria-pressed", String(data.favorited));
          button.title = data.favorited ? "Удалить из избранного" : "Добавить в избранное";
          if (isFavoritesPage && !data.favorited) {
            button.closest(".project-card").remove();
            if (!document.querySelector(".project-card")) {
              const template = document.getElementById("empty-favorite-template");
              document.querySelector(".projects-grid").append(template.content.cloneNode(true));
            }
          }
        } catch (error) {
          window.toast("Не удалось изменить избранное. Попробуйте ещё раз.", {type: "error"});
        } finally {
          button.disabled = false;
        }
      });
    });
  });
</script>
