/* OOPsVerse Interactive Client Scripts */

(function () {
  "use strict";

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }

  // 1. Live image preview for background and avatar file inputs
  document.querySelectorAll("[data-preview-target]").forEach(function (input) {
    input.addEventListener("change", function (event) {
      const file = event.target.files && event.target.files[0];
      const targetId = input.getAttribute("data-preview-target");
      const previewEl = document.getElementById(targetId);
      if (!file || !previewEl) return;

      const reader = new FileReader();
      reader.onload = function (e) {
        if (previewEl.tagName === "IMG") {
          previewEl.src = e.target.result;
        } else {
          previewEl.style.backgroundImage = "url('" + e.target.result + "')";
          previewEl.textContent = "";
        }
      };
      reader.readAsDataURL(file);
    });
  });

  // 2. Integrated Java Compiler + Session Code Persistence
  const editorEl = document.getElementById("javaCodeEditor");
  const stdinEl = document.getElementById("javaStdinInput");
  const runBtn = document.getElementById("runJavaBtn");
  const resetBtn = document.getElementById("resetJavaBtn");
  const copyBtn = document.getElementById("copyJavaBtn");
  const outputEl = document.getElementById("compilerOutputBox");
  const statusEl = document.getElementById("compilerStatusBadge");

  if (editorEl) {
    const topicSlug = editorEl.getAttribute("data-topic-slug") || "default";
    const topicId = editorEl.getAttribute("data-topic-id") || "";
    const storageKey = "oopsverse_java_code_" + topicSlug;
    const starterCode = editorEl.getAttribute("data-starter-code") || editorEl.value;

    const saved = sessionStorage.getItem(storageKey);
    if (saved !== null) {
      editorEl.value = saved;
    }

    editorEl.addEventListener("input", function () {
      sessionStorage.setItem(storageKey, editorEl.value);
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        editorEl.value = starterCode;
        sessionStorage.removeItem(storageKey);
        if (outputEl) outputEl.textContent = "Editor reset to starter template.";
        if (statusEl) {
          statusEl.className = "badge text-bg-secondary";
          statusEl.textContent = "Reset";
        }
      });
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        navigator.clipboard.writeText(editorEl.value).then(function () {
          const prev = copyBtn.textContent;
          copyBtn.textContent = "Copied!";
          setTimeout(function () {
            copyBtn.textContent = prev;
          }, 1500);
        });
      });
    }

    if (runBtn) {
      runBtn.addEventListener("click", async function () {
        runBtn.disabled = true;
        runBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Running...';
        if (statusEl) {
          statusEl.className = "badge text-bg-info";
          statusEl.textContent = "Compiling & Executing...";
        }

        try {
          const response = await fetch("/compiler/run", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": getCsrfToken(),
            },
            body: JSON.stringify({
              code: editorEl.value,
              stdin: stdinEl ? stdinEl.value : "",
              topic_id: topicId,
            }),
          });
          const data = await response.json();
          const lines = [];
          if (data.error_message) {
            lines.push("[Configuration / Service Message]\n" + data.error_message);
          }
          if (data.compile_output) {
            lines.push("[Compilation Errors]\n" + data.compile_output);
          }
          if (data.stdout) {
            lines.push(data.stdout);
          }
          if (data.stderr) {
            lines.push("[Runtime Stderr]\n" + data.stderr);
          }
          if (lines.length === 0) {
            lines.push("(Program exited with no output)");
          }
          if (outputEl) {
            outputEl.textContent = lines.join("\n").trim();
            outputEl.style.color = data.ok ? "#86efac" : "#fca5a5";
          }
          if (statusEl) {
            statusEl.className = data.ok ? "badge text-bg-success" : "badge text-bg-danger";
            statusEl.textContent = data.ok
              ? "Success (" + (data.execution_time_ms || 0) + " ms)"
              : "Execution / Compile Issue";
          }
        } catch (err) {
          if (outputEl) {
            outputEl.textContent = "Network error communicating with compiler proxy.";
            outputEl.style.color = "#fca5a5";
          }
          if (statusEl) {
            statusEl.className = "badge text-bg-danger";
            statusEl.textContent = "Request Failed";
          }
        } finally {
          runBtn.disabled = false;
          runBtn.textContent = "Run Java Code";
        }
      });
    }
  }

  // 3. Genuine Active-Learning Time Heartbeat (ignores idle/hidden tabs)
  const trackerEl = document.getElementById("topicActivityTracker");
  if (trackerEl) {
    const heartbeatUrl = trackerEl.getAttribute("data-heartbeat-url");
    let lastInteractionAt = Date.now();
    const markActive = function () {
      lastInteractionAt = Date.now();
    };
    ["mousemove", "keydown", "scroll", "click", "touchstart"].forEach(function (evt) {
      window.addEventListener(evt, markActive, { passive: true });
    });

    setInterval(function () {
      const isVisible = document.visibilityState === "visible";
      const recentlyActive = Date.now() - lastInteractionAt < 45000;
      if (isVisible && recentlyActive && heartbeatUrl) {
        fetch(heartbeatUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrfToken(),
          },
          body: JSON.stringify({ seconds: 15 }),
        }).catch(function () {});
      }
    }, 15000);
  }
})();
