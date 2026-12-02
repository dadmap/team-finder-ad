// Project actions use the server response as the source of the current state.
document.addEventListener("DOMContentLoaded", () => {
  async function post(url) {
    const response = await fetch(url, {
      method: "POST",
      headers: {"X-CSRFToken": window.getCookie("csrftoken")}
    });
    if (response.redirected) throw new Error("Войдите в аккаунт и повторите действие.");
    const data = await response.json();
    if (!response.ok || data.status !== "ok") {
      throw new Error(data.message || "Не удалось выполнить действие.");
    }
    return data;
  }

  const completeBtn = document.getElementById("complete-project-btn");
  if (completeBtn) {
    completeBtn.addEventListener("click", async () => {
      if (completeBtn.disabled) return;
      completeBtn.disabled = true;
      try {
        await post(`/projects/${completeBtn.dataset.id}/complete/`);
        document.querySelector(".project-status-black").textContent = "Закрыт";
        completeBtn.remove();
        window.toast("Проект завершён");
      } catch (error) {
        window.toast(error.message, {type: "error"});
      } finally {
        completeBtn.disabled = false;
      }
    });
  }

  const button = document.getElementById("participate-btn");
  if (!button) return;
  const list = document.getElementById("participants-list");
  const count = document.getElementById("participants-count");
  button.addEventListener("click", async () => {
    if (button.disabled) return;
    button.disabled = true;
    try {
      const data = await post(`/projects/${button.dataset.project}/toggle-participate/`);
      button.textContent = data.participant ? "Отказаться от участия" : "Участвовать";
      const memberId = `participant-${button.dataset.userId}`;
      document.getElementById(memberId)?.remove();
      if (data.participant) {
        document.getElementById("no-participants")?.remove();
        const link = document.createElement("a");
        link.href = `/users/${button.dataset.userId}/`;
        link.id = memberId;
        const item = document.createElement("div");
        item.className = "participant-item";
        const avatar = document.createElement("img");
        avatar.src = button.dataset.userAvatar;
        avatar.alt = "Аватар";
        avatar.className = "participant-avatar";
        const info = document.createElement("div");
        info.className = "participant-info";
        const name = document.createElement("span");
        name.className = "participant-name";
        name.textContent = button.dataset.userName;
        const role = document.createElement("span");
        role.className = "participant-role";
        role.textContent = "Участник";
        info.append(name, role);
        item.append(avatar, info);
        link.append(item);
        list.append(link);
      }
      count.textContent = data.participants_count;
      if (!data.participant && button.dataset.projectStatus === "closed") {
        button.remove();
      }
      if (!data.participants_count) {
        const empty = document.createElement("p");
        empty.id = "no-participants";
        empty.textContent = "Пока нет участников";
        list.append(empty);
      }
    } catch (error) {
      window.toast(error.message || "Ошибка сети", {type: "error"});
    } finally {
      button.disabled = false;
    }
  });
});
