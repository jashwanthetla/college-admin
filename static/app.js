const token = () => sessionStorage.getItem("token");

function nav() {
  document.body.insertAdjacentHTML("afterbegin",
    '<nav><a href="/">Home</a><a href="/students.html">Students</a><a href="/faculty.html">Faculty</a>' +
    (token() ? '<a href="#" onclick="logout()">Logout</a>' : '<a href="/login.html">Login</a>') + "</nav>");
}

function logout() {
  sessionStorage.clear();
  location.href = "/login.html";
}

async function api(path, method = "GET", body) {
  const res = await fetch("/api" + path, {
    method,
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + token() },
    body: body && JSON.stringify(body),
  });
  if (res.status === 401 && path !== "/login") return logout();
  const data = res.status === 204 ? null : await res.json();
  if (!res.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map(e => e.loc.at(-1) + ": " + e.msg).join(", ")
      : data.detail;
    throw new Error(res.status + " - " + detail);
  }
  return data;
}

// One page script for both Students and Faculty
function crudPage(name, extra, label) {
  if (!token()) return logout();
  const fields = ["name", "email", "department", extra];
  const $ = id => document.getElementById(id);
  let rows = [], editing = null, sort = "id", order = "asc";

  document.querySelector("main").innerHTML = `
    <h2>${name[0].toUpperCase() + name.slice(1)}</h2>
    <form id="form">
      ${fields.map(f => `<input id="${f}" placeholder="${f === extra ? label : f}" required
        ${f === extra ? 'type="number" step="any"' : ""}>`).join("")}
      <button>Save</button><button type="reset">Clear</button>
    </form>
    <p id="msg"></p>
    <input id="search" placeholder="Search name, email, department">
    <input id="min" type="number" step="any" placeholder="Min ${label}">
    <input id="max" type="number" step="any" placeholder="Max ${label}">
    <table><thead><tr>${["id", ...fields].map(f => `<th data-f="${f}">${f} ↕</th>`).join("")}<th>actions</th></tr></thead>
    <tbody></tbody></table>`;

  const run = async fn => {
    $("msg").textContent = "";
    try { await fn(); } catch (e) { $("msg").textContent = e.message; }
  };

  const load = () => run(async () => {
    const params = new URLSearchParams({ search: $("search").value, sort, order });
    for (const k of ["min", "max"]) if ($(k).value) params.set(k, $(k).value);
    rows = await api(`/${name}?${params}`);
    const body = document.querySelector("tbody");
    body.replaceChildren();
    for (const row of rows) {
      const tr = body.insertRow();
      for (const f of ["id", ...fields]) tr.insertCell().textContent = row[f];
      const cell = tr.insertCell();
      const button = (text, fn) => {
        const b = document.createElement("button");
        b.textContent = text;
        b.onclick = fn;
        cell.append(b);
      };
      button("Edit", () => { editing = row.id; fields.forEach(f => $(f).value = row[f]); });
      button("Delete", () => confirm("Delete " + row.name + "?") &&
        run(async () => { await api(`/${name}/${row.id}`, "DELETE"); await load(); }));
    }
  });

  $("form").onsubmit = e => {
    e.preventDefault();
    run(async () => {
      const data = Object.fromEntries(fields.map(f => [f, $(f).value]));
      await api(editing ? `/${name}/${editing}` : `/${name}`, editing ? "PUT" : "POST", data);
      $("form").reset();
      await load();
    });
  };
  $("form").onreset = () => editing = null;
  ["search", "min", "max"].forEach(id => $(id).oninput = load);
  document.querySelectorAll("th[data-f]").forEach(th => th.onclick = () => {
    order = sort === th.dataset.f && order === "asc" ? "desc" : "asc";
    sort = th.dataset.f;
    load();
  });
  load();
}
