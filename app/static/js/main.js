export const workspaceKey = "youtube-intelligence.workspace.v1";
const videoIdPattern = /^[\w-]{11}$/;

export function readWorkspace() {
  try {
    const state = JSON.parse(sessionStorage.getItem(workspaceKey));
    if (state && videoIdPattern.test(state.video?.video_id) &&
        typeof state.sessionId === "string" && Array.isArray(state.turns)) {
      return state;
    }
  } catch {
    // An unavailable or expired browser session can start again from the home page.
  }
  return null;
}

export async function postJson(url, payload) {
  let response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload),
    });
  } catch {
    throw new Error("Could not reach the server. Check the connection and try again.");
  }
  const result = await response.json().catch(() => null);
  if (!response.ok || result?.status !== "success") {
    throw new Error(result?.message || "The server could not complete the request. Try again.");
  }
  return result;
}

function videoIdFromLink(value) {
  const input = value.trim();
  let url;
  try {
    url = new URL(/^https?:\/\//i.test(input) ? input : "https://" + input);
  } catch {
    return null;
  }
  let id;
  if (url.hostname === "youtu.be") {
    id = url.pathname.replace(/^\/|\/$/g, "");
  } else if (["youtube.com", "www.youtube.com", "m.youtube.com"].includes(url.hostname)) {
    if (url.pathname === "/watch") id = url.searchParams.get("v");
    else id = url.pathname.match(/^\/(?:shorts|embed|live)\/([^/]+)/)?.[1];
  }
  return typeof id === "string" && videoIdPattern.test(id) ? id : null;
}

function setupVideoForm(form) {
  const input = document.querySelector("#video-url");
  const submit = document.querySelector("#process");
  const sample = document.querySelector("#use-sample");
  const status = document.querySelector("#video-status");
  function setBusy(busy) {
    submit.disabled = sample.disabled = input.readOnly = busy;
    form.setAttribute("aria-busy", String(busy));
  }

  input.addEventListener("input", () => {
    input.removeAttribute("aria-invalid");
    status.textContent = "";
  });
  sample.addEventListener("click", () => {
    input.value = sample.dataset.url;
    form.requestSubmit();
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (submit.disabled) return;
    const id = videoIdFromLink(input.value);
    status.classList.remove("error");
    if (!id) {
      input.setAttribute("aria-invalid", "true");
      status.classList.add("error");
      status.textContent = "Enter a YouTube video link, such as youtube.com/watch?v=… or youtu.be/…";
      input.focus();
      return;
    }
    input.removeAttribute("aria-invalid");
    setBusy(true);
    status.textContent = "Processing the transcript. This may take a moment…";
    try {
      const video = await postJson(form.action, {url: "https://www.youtube.com/watch?v=" + id});
      if (video.video_id !== id) throw new Error("The server returned a different video. Try again.");
      const previous = readWorkspace();
      const state = previous?.video.video_id === id ? previous : {
        sessionId: Array.from(crypto.getRandomValues(new Uint8Array(16)),
          byte => byte.toString(16).padStart(2, "0")).join(""),
        turns: [],
      };
      state.video = video;
      try {
        sessionStorage.setItem(workspaceKey, JSON.stringify(state));
      } catch {
        throw new Error("Allow browser session storage to open the video chat.");
      }
      window.location.assign(form.dataset.chatUrl);
    } catch (error) {
      status.classList.add("error");
      status.textContent = error.message;
    } finally {
      setBusy(false);
    }
  });
}

const videoForm = document.querySelector("#video-form");
if (videoForm) setupVideoForm(videoForm);
window.addEventListener("pageshow", (event) => {
  if (event.persisted) window.location.reload();
});
