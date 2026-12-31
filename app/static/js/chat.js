import {postJson, readWorkspace, workspaceKey} from "./main.js";

function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

function startChat(state) {
  const {video, sessionId} = state;
  const session = {video_id: video.video_id, session_id: sessionId};
  const embedUrl = "https://www.youtube-nocookie.com/embed/" + video.video_id;
  const watchUrl = "https://www.youtube.com/watch?v=" + video.video_id;
  const player = document.querySelector("#player");
  const watch = document.querySelector("#watch");
  const form = document.querySelector("#question-form");
  const question = document.querySelector("#question");
  const send = document.querySelector("#send");
  const reset = document.querySelector("#reset");
  const status = document.querySelector("#chat-status");
  const conversation = document.querySelector("#conversation");
  const empty = document.querySelector("#chat-empty");
  const suggestion = document.querySelector("#suggestion");
  const workspace = document.querySelector("#workspace");
  workspace.hidden = false;
  player.src = embedUrl;
  watch.href = watchUrl;
  document.querySelector("#language").textContent = video.language === "en" ? "English" : video.language;
  document.querySelector("#chunks").textContent = video.total_chunks;
  document.querySelector("#processing").textContent = video.processing_time_seconds + " s";

  function showStatus(message, isError = false) {
    status.textContent = message;
    status.classList.toggle("error", isError);
  }

  function save() {
    try {
      sessionStorage.setItem(workspaceKey, JSON.stringify(state));
    } catch {
      showStatus("Browser storage is full or unavailable. This chat may not survive a refresh.", true);
    }
  }

  function setBusy(busy) {
    form.setAttribute("aria-busy", String(busy));
    send.disabled = question.readOnly = suggestion.disabled = busy;
    reset.disabled = busy || state.turns.length === 0;
  }

  function addSources(reply, sources) {
    const links = element("div", "citations", "");
    for (const source of sources) {
      if (!/^(?:\d+:)?\d{1,2}:[0-5]\d$/.test(source.start_time)) continue;
      const seconds = source.start_time.split(":").reduce((sum, part) => sum * 60 + Number(part), 0);
      const link = element("a", "citation", "▶ " + source.start_time);
      link.href = watchUrl + "&t=" + seconds + "s";
      link.setAttribute("aria-label", "Play source at " + source.start_time);
      link.addEventListener("click", event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        player.src = embedUrl + "?start=" + seconds + "&autoplay=1";
        watch.href = link.href;
        player.scrollIntoView({block: "nearest"});
        showStatus("Player moved to " + source.start_time + ".");
      });
      links.append(link);
    }
    if (links.childElementCount) reply.append(links);
  }

  function renderTurn(turn) {
    empty.hidden = true;
    const pair = element("article", "turn", "");
    const prompt = element("div", "user-message", "");
    prompt.append(element("strong", "speaker", "You"), element("p", "message-body", turn.question));
    const reply = element("div", "reply", "");
    reply.append(element("strong", "speaker", "Assistant"), element("p", "message-body", turn.answer));
    addSources(reply, turn.sources || []);
    const metrics = [];
    if (Number.isFinite(turn.response_time_seconds)) metrics.push(turn.response_time_seconds + " s");
    if (Number.isFinite(turn.token_usage?.total_tokens)) {
      metrics.push(turn.token_usage.total_tokens.toLocaleString() + " tokens");
    }
    if (metrics.length) reply.append(element("p", "metrics", metrics.join(" · ")));
    pair.append(prompt, reply);
    conversation.append(pair);
    conversation.scrollTop = conversation.scrollHeight;
  }

  state.turns.forEach(renderTurn);
  setBusy(false);
  suggestion.addEventListener("click", () => {
    question.value = "What are the main ideas in this video?";
    question.focus();
  });
  question.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (send.disabled) return;
    const prompt = question.value.trim();
    if (!prompt) {
      showStatus("Enter a question first.", true);
      question.focus();
      return;
    }
    setBusy(true);
    showStatus("Reading the transcript…");
    try {
      const turn = await postJson(form.action, {...session, question: prompt});
      if (typeof turn.answer !== "string") throw new Error("No answer received. Please try again.");
      turn.question = prompt;
      state.turns.push(turn);
      renderTurn(turn);
      question.value = "";
      showStatus("");
      save();
    } catch (error) {
      showStatus(error.message, true);
    } finally {
      setBusy(false);
      question.focus();
    }
  });
  reset.addEventListener("click", async () => {
    if (reset.disabled || !window.confirm("Clear this conversation for the selected video?")) return;
    setBusy(true);
    showStatus("Clearing conversation…");
    try {
      await postJson(reset.dataset.url, session);
      state.turns = [];
      conversation.replaceChildren(empty);
      empty.hidden = false;
      question.value = "";
      showStatus("Conversation cleared.");
      save();
    } catch (error) {
      showStatus(error.message, true);
    } finally {
      setBusy(false);
      question.focus();
    }
  });
}

const state = readWorkspace();
if (state) startChat(state);
else document.querySelector("#no-video").hidden = false;
