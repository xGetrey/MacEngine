// Texts in the page's language, written by build.py
var UI = (function () {
    var el = document.getElementById("ui-strings");
    return el ? JSON.parse(el.textContent) : {};
})();

(function () {
    var html = document.documentElement;
    var copyText = { copy: UI.copy || "Copy", done: UI.copied || "Copied" };

    // Light / dark mode. Dark is the default, the choice is remembered.
    var themeBtn = document.querySelector(".theme-btn");
    if (themeBtn) {
        var themeMeta = document.querySelector('meta[name="theme-color"]');
        var showTheme = function () {
            var light = html.getAttribute("data-theme") === "light";
            var label = light ? (UI.themeDark || "Switch to dark mode") : (UI.themeLight || "Switch to light mode");
            themeBtn.setAttribute("aria-label", label);
            themeBtn.title = label;
            if (themeMeta) themeMeta.content = light ? "#f6f7fb" : "#0a0d1b";
        };
        themeBtn.addEventListener("click", function () {
            var light = html.getAttribute("data-theme") !== "light";
            if (light) html.setAttribute("data-theme", "light");
            else html.removeAttribute("data-theme");
            try { localStorage.setItem("theme", light ? "light" : "dark"); } catch (e) {}
            showTheme();
        });
        showTheme();
    }

    // Language menu: close it when clicking outside or pressing Escape
    var langMenu = document.querySelector(".lang-menu");
    if (langMenu) {
        document.addEventListener("click", function (e) {
            if (langMenu.open && !langMenu.contains(e.target)) langMenu.open = false;
        });
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && langMenu.open) {
                langMenu.open = false;
                langMenu.querySelector("summary").focus();
            }
        });
    }

    var toggle = document.querySelector(".nav-toggle");
    var nav = document.querySelector(".main-nav");
    if (toggle && nav) {
        var setMenu = function (open) {
            nav.classList.toggle("open", open);
            document.body.classList.toggle("menu-open", open);
            toggle.setAttribute("aria-expanded", open ? "true" : "false");
            toggle.textContent = open ? "✕" : "☰";
        };
        toggle.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
        nav.addEventListener("click", function (e) {
            if (e.target.closest("a") || e.target.closest(".search-btn")) setMenu(false);
        });
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && nav.classList.contains("open")) setMenu(false);
        });
        window.addEventListener("resize", function () {
            if (window.innerWidth > 1020 && nav.classList.contains("open")) setMenu(false);
        });
    }

    var sidebar = document.querySelector(".docs-sidebar");
    var docsToggle = document.querySelector(".docs-nav-toggle");
    if (sidebar && docsToggle) {
        var setDocs = function (open) {
            sidebar.classList.toggle("open", open);
            docsToggle.setAttribute("aria-expanded", open ? "true" : "false");
        };
        docsToggle.addEventListener("click", function () { setDocs(!sidebar.classList.contains("open")); });
        document.addEventListener("click", function (e) {
            if (sidebar.classList.contains("open") && !sidebar.contains(e.target)) setDocs(false);
        });
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape") setDocs(false);
        });
    }

    document.querySelectorAll(".code-block").forEach(function (block) {
        var pre = block.querySelector("pre");
        if (!pre || !navigator.clipboard) return;
        var button = document.createElement("button");
        button.type = "button";
        button.className = "copy-btn";
        button.textContent = copyText.copy;
        button.addEventListener("click", function () {
            navigator.clipboard.writeText(Array.prototype.map.call(pre.querySelectorAll(".ln"), function (l) { return l.textContent.replace(/\s+$/, ""); }).join("\n")).then(function () {
                button.textContent = copyText.done;
                setTimeout(function () { button.textContent = copyText.copy; }, 1500);
            });
        });
        block.appendChild(button);
    });

    var tocLinks = document.querySelectorAll(".docs-toc a");
    if (tocLinks.length && "IntersectionObserver" in window) {
        var byId = {};
        tocLinks.forEach(function (link) { byId[link.getAttribute("href").slice(1)] = link; });
        var headings = Array.prototype.filter.call(
            document.querySelectorAll(".docs-content h2[id], .docs-content h3[id]"),
            function (h) { return byId[h.id]; }
        );
        var visible = {};
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) { visible[entry.target.id] = entry.isIntersecting; });
            var current = null;
            for (var i = 0; i < headings.length; i++) {
                if (visible[headings[i].id]) { current = headings[i].id; break; }
            }
            if (!current) return;
            tocLinks.forEach(function (link) { link.classList.remove("active"); });
            byId[current].classList.add("active");
        }, { rootMargin: "-60px 0px -65% 0px" });
        headings.forEach(function (h) { observer.observe(h); });
    }
})();

(function () {
    var html = document.documentElement;
    var root = html.getAttribute("data-lang-root") || "";

    var versionSelect = document.querySelector(".version-select select");
    if (versionSelect) {
        versionSelect.addEventListener("change", function () {
            if (versionSelect.value) window.location.href = versionSelect.value;
        });
    }

    var apiFilter = document.getElementById("api-filter");
    if (apiFilter) {
        var rows = document.querySelectorAll("#api-table tbody tr");
        var count = document.getElementById("api-count");
        var empty = document.getElementById("api-empty");
        // Filter by name, kind and topic only, not by the parameter types in the signature
        var texts = Array.prototype.map.call(rows, function (row) {
            var text = row.textContent;
            var sig = row.querySelector(".api-sig");
            if (sig) text = text.replace(sig.textContent, " ");
            return text.toLowerCase();
        });
        var update = function () {
            var q = apiFilter.value.trim().toLowerCase();
            var shown = 0;
            rows.forEach(function (row, i) {
                var match = !q || texts[i].indexOf(q) !== -1;
                row.hidden = !match;
                if (match) shown++;
            });
            count.textContent = shown + " / " + rows.length;
            empty.hidden = shown !== 0;
        };
        apiFilter.addEventListener("input", update);
        update();
    }

    var overlay = document.querySelector(".search-overlay");
    var openButton = document.querySelector(".search-btn");
    if (!overlay || !openButton) return;
    var input = overlay.querySelector(".search-input");
    var list = overlay.querySelector(".search-results");
    var emptyText = overlay.querySelector(".search-empty");
    var hint = overlay.querySelector(".search-hint");
    var selected = -1;
    var lastFocus = null;

    var TYPE_LABELS = UI.types || { page: "Page", section: "Topic", api: "API", example: "Example", faq: "FAQ", release: "Release" };
    var SUGGESTIONS = UI.suggestions || ["position", "collision", "animation", "sound", "text", "mouse", "keyboard", "camera"];
    var GROUPS = UI.groups || ["Exact match", "Topics", "More results"];

    function normalize(s) {
        return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
    }

    // "IsPhysicalKeyDown(Key::A)" -> "is physical key down key a"
    function splitWords(s) {
        return normalize((s || "").replace(/([a-z])([A-Z])/g, "$1 $2").replace(/([A-Za-z])([0-9])/g, "$1 $2"))
            .split(/[^a-z0-9]+/).filter(Boolean);
    }

    function unique(words) {
        var seen = {}, out = [];
        words.forEach(function (w) { if (!seen[w]) { seen[w] = true; out.push(w); } });
        return out;
    }

    var data = null;
    var indexState = "none";
    var waiting = [];
    function loadIndex(done) {
        if (indexState === "ready") { done(); return; }
        waiting.push(done);
        if (indexState === "loading") return;
        indexState = "loading";
        var script = document.createElement("script");
        script.src = html.getAttribute("data-search-index");
        script.onload = function () {
            indexState = "ready";
            data = null;
            var callbacks = waiting; waiting = [];
            callbacks.forEach(function (cb) { cb(); });
        };
        script.onerror = function () { indexState = "none"; waiting = []; };
        document.head.appendChild(script);
    }

    function getData() {
        if (data) return data;
        if (!window.MACENGINE_SEARCH) return [];
        data = window.MACENGINE_SEARCH.map(function (e) {
            // For functions, the name counts more than the parameter names.
            var head = e.h || "";
            if (e.t === "api") {
                head = head.replace(/\([^)]*\)/g, " ");
            }
            return {
                e: e,
                name: normalize(head).replace(/[^a-z0-9]/g, ""),
                title: unique(splitWords(head).concat(normalize(head).split(/[^a-z0-9]+/).filter(Boolean))),
                params: e.t === "api" ? unique(splitWords((e.h.match(/\(([^)]*)\)/g) || []).join(" "))) : [],
                own: unique(splitWords(e.a)),
                keys: unique(splitWords(e.k)),
                page: unique(splitWords(e.p)),
                text: normalize(e.x)
            };
        });
        return data;
    }

    function distance(a, b, max) {
        if (Math.abs(a.length - b.length) > max) return max + 1;
        var prev = [], cur = [], i, j;
        for (j = 0; j <= b.length; j++) prev[j] = j;
        for (i = 1; i <= a.length; i++) {
            cur = [i];
            var rowMin = i;
            for (j = 1; j <= b.length; j++) {
                cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
                if (cur[j] < rowMin) rowMin = cur[j];
            }
            if (rowMin > max) return max + 1;
            prev = cur;
        }
        return prev[b.length];
    }

    // How well one typed word matches one word of the index (0 = not at all, 1 = exact).
    function wordScore(term, word) {
        if (word === term) return 1;
        // Word endings: "pozícióját" should still find "pozíció".
        if (term.length >= 5 && word.length >= 4 && term.indexOf(word) === 0) return 0.7;
        // Short words with an ending: "kört" finds "kör", "képet" finds "kép".
        if (term.length >= 4 && word.length >= 3 && term.indexOf(word) === 0 && term.length - word.length <= 2) return 0.6;
        // Unfinished word: "anim" finds "animáció".
        if (term.length >= 2 && word.indexOf(term) === 0) return term.length >= 4 ? 0.75 : 0.6;
        var common = 0;
        while (common < term.length && common < word.length && term[common] === word[common]) common++;
        if (common >= 5 && common >= Math.min(term.length, word.length) - 3) return 0.65;
        // Small typos, only for longer words so short words don't match everything.
        if (term.length >= 5) {
            var max = term.length >= 8 ? 2 : 1;
            if (distance(term, word, max) <= max) return 0.5;
            if (term.length >= 6 && word.length > term.length && distance(term, word.slice(0, term.length), 1) <= 1) return 0.4;
        }
        return 0;
    }

    function bestIn(term, words) {
        var best = 0;
        for (var i = 0; i < words.length && best < 1; i++) {
            var s = wordScore(term, words[i]);
            if (s > best) best = s;
        }
        return best;
    }

    function termScore(term, d) {
        var score = 0;
        if (d.e.t === "api") {
            if (d.name === term) score = 40;
            else if (term.length >= 3 && d.name.indexOf(term) === 0) score = 26;
        }
        score = Math.max(score, bestIn(term, d.title) * 20);
        score = Math.max(score, bestIn(term, d.own) * 16);
        score = Math.max(score, bestIn(term, d.keys) * (d.e.t === "api" ? 8 : 16));
        score = Math.max(score, bestIn(term, d.params) * 7);
        score = Math.max(score, bestIn(term, d.page) * 5);
        if (term.length >= 3 && d.text.indexOf(term) !== -1) score = Math.max(score, 4);
        return score;
    }

    var TYPE_BONUS = { section: 2, api: 1, page: 1, example: 1, faq: 1, release: -2 };
    var STOP_WORDS = { a: 1, az: 1, egy: 1, es: 1, is: 1, be: 1, ki: 1, meg: 1, hogy: 1, van: 1, kell: 1, mit: 1, hogyan: 1, the: 1, an: 1, to: 1, of: 1, how: 1, "do": 1, i: 1, my: 1, "in": 1, "with": 1, and: 1, can: 1, what: 1 };

    // A result counts as a "topic" when it is a page or a section and every
    // typed word matches its title or keywords well (not just the body text).
    var STRONG = 11;
    var MAX_TOPICS = 6;

    // Returns groups of results: the exact function match (if any), then the
    // topics, then everything else that matched, each sorted by relevance.
    function search(q) {
        var terms = unique(splitWords(q).concat(normalize(q).split(/\s+/).filter(Boolean)))
            .filter(function (t) { return (t.length >= 2 || /[0-9]/.test(t)) && !STOP_WORDS[t]; });
        if (!terms.length) return [];
        var compact = normalize(q).replace(/[^a-z0-9]/g, "");
        // Only a real function name ("IsKeyDown", "lerp(") counts as an exact match,
        // so a plain word like "draw" still shows the Drawing topic first.
        var looksLikeCode = /[A-Z(]/.test(q.slice(1)) || /\(/.test(q) || compact.length >= 7;
        var exact = [], topics = [], all = [], partial = [];
        getData().forEach(function (d) {
            var total = 0, matched = 0, weakest = Infinity;
            for (var i = 0; i < terms.length; i++) {
                var s = termScore(terms[i], d);
                if (s > 0) { matched++; total += s; }
                if (s < weakest) weakest = s;
            }
            if (!matched) return;
            total += TYPE_BONUS[d.e.t] || 0;
            var item = { e: d.e, score: total, matched: matched };
            if (d.e.t === "api" && looksLikeCode && d.name === compact) exact.push(item);
            else if ((d.e.t === "page" || d.e.t === "section") && matched === terms.length && weakest >= STRONG) topics.push(item);
            else if (matched === terms.length) all.push(item);
            else partial.push(item);
        });
        var byScore = function (a, b) { return b.score - a.score; };
        topics.sort(function (a, b) {
            return (a.e.t === "page" ? 0 : 1) - (b.e.t === "page" ? 0 : 1) || byScore(a, b);
        });
        all = topics.slice(MAX_TOPICS).concat(all).sort(byScore);
        topics = topics.slice(0, MAX_TOPICS);
        if (exact.length + topics.length + all.length < 8 && terms.length > 1) {
            partial.sort(function (a, b) { return b.matched - a.matched || b.score - a.score; });
            all = all.concat(partial.slice(0, 8 - exact.length - topics.length - all.length));
        }
        var seen = {}, count = 0;
        function take(list) {
            var out = [];
            for (var i = 0; i < list.length && count < 30; i++) {
                var key = list[i].e.u + "|" + list[i].e.h;
                if (seen[key]) continue;
                seen[key] = true;
                out.push(list[i].e);
                count++;
            }
            return out;
        }
        return [
            { label: GROUPS[0], items: take(exact) },
            { label: GROUPS[1], items: take(topics) },
            { label: GROUPS[2], items: take(all) }
        ].filter(function (g) { return g.items.length; });
    }

    function escapeHtml(s) {
        return String(s).replace(/[&<>"]/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
        });
    }

    function snippet(text, terms) {
        text = text || "";
        var n = normalize(text);
        for (var t = 0; t < terms.length; t++) {
            var term = terms[t];
            if (term.length < 3) continue;
            var i = n.indexOf(term);
            if (i === -1) continue;
            var start = Math.max(0, i - 40);
            var end = Math.min(text.length, i + term.length + 80);
            return (start > 0 ? "…" : "") + escapeHtml(text.slice(start, i)) +
                "<mark>" + escapeHtml(text.slice(i, i + term.length)) + "</mark>" +
                escapeHtml(text.slice(i + term.length, end)) + (end < text.length ? "…" : "");
        }
        return escapeHtml(text.slice(0, 130)) + (text.length > 130 ? "…" : "");
    }

    function renderSuggestions() {
        hint.innerHTML = "";
        var label = document.createElement("span");
        label.textContent = UI["try"] || "Try: ";
        hint.appendChild(label);
        SUGGESTIONS.forEach(function (word) {
            var b = document.createElement("button");
            b.type = "button";
            b.className = "search-chip";
            b.textContent = word;
            b.addEventListener("click", function () { input.value = word; input.focus(); render(); });
            hint.appendChild(b);
        });
    }

    function render() {
        var q = input.value.trim();
        var groups = search(q);
        var terms = unique(normalize(q).split(/\s+/).filter(Boolean));
        list.innerHTML = "";
        selected = groups.length ? 0 : -1;
        var i = 0;
        groups.forEach(function (group) {
            var head = document.createElement("li");
            head.className = "sr-group";
            head.setAttribute("role", "presentation");
            head.textContent = group.label;
            list.appendChild(head);
            group.items.forEach(function (e) { addResult(e, i++); });
        });
        function addResult(e, i) {
            var li = document.createElement("li");
            li.setAttribute("role", "option");
            var a = document.createElement("a");
            a.href = root + e.u;
            var title = e.t === "api" ? "<code>" + escapeHtml(e.h) + "</code>" : escapeHtml(e.h);
            a.innerHTML = '<span class="sr-head"><span class="sr-type sr-type-' + e.t + '">' + TYPE_LABELS[e.t] + "</span>" +
                '<span class="sr-title">' + title + "</span></span>" +
                (e.t !== "page" ? '<span class="sr-page">' + escapeHtml(e.p) + "</span>" : "") +
                (e.x ? '<span class="sr-text">' + snippet(e.x, terms) + "</span>" : "");
            a.addEventListener("click", close);
            li.appendChild(a);
            if (i === 0) li.classList.add("selected");
            list.appendChild(li);
        }
        var loading = indexState !== "ready";
        emptyText.hidden = !(q && !groups.length && !loading);
        hint.hidden = !!q;
    }

    function move(delta) {
        var items = list.querySelectorAll('li[role="option"]');
        if (!items.length) return;
        items[selected] && items[selected].classList.remove("selected");
        selected = (selected + delta + items.length) % items.length;
        items[selected].classList.add("selected");
        items[selected].scrollIntoView({ block: "nearest" });
    }

    function open() {
        lastFocus = document.activeElement;
        overlay.hidden = false;
        document.body.style.overflow = "hidden";
        input.focus();
        input.select();
        renderSuggestions();
        render();
        loadIndex(render);
    }

    function close() {
        overlay.hidden = true;
        document.body.style.overflow = "";
        if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    openButton.addEventListener("click", open);
    var closeButton = overlay.querySelector(".search-close");
    if (closeButton) closeButton.addEventListener("click", close);
    overlay.addEventListener("mousedown", function (e) { if (e.target === overlay) close(); });
    input.addEventListener("input", render);
    input.addEventListener("keydown", function (e) {
        if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
        else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
        else if (e.key === "Enter") {
            var link = list.querySelector("li.selected a");
            if (link) { e.preventDefault(); close(); window.location.href = link.href; }
        }
    });
    var params = new URLSearchParams(window.location.search);
    if (params.get("q")) {
        input.value = params.get("q");
        open();
    }

    document.addEventListener("keydown", function (e) {
        var typing = /input|textarea|select/i.test((e.target || {}).tagName || "");
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); overlay.hidden ? open() : close(); }
        else if (e.key === "/" && !typing && overlay.hidden) { e.preventDefault(); open(); }
        else if (e.key === "Escape" && !overlay.hidden) { close(); }
    });
})();

(function () {
    var videos = document.querySelectorAll("video[data-autoplay]");
    if (!videos.length) return;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
        videos.forEach(function (v) { v.controls = true; v.preload = "metadata"; });
        return;
    }
    var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            var v = entry.target;
            if (entry.isIntersecting) {
                var p = v.play();
                if (p && p.catch) p.catch(function () { v.controls = true; });
            } else {
                v.pause();
            }
        });
    }, { rootMargin: "200px 0px" });
    videos.forEach(function (v) { observer.observe(v); });
})();
