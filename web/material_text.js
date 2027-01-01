const FOUND_STATUS = {
  found: { label: "Found", mark: "yes" },
  not_found: { label: "Not found yet", mark: "no" },
  later: { label: "Opens after", mark: "no" },
  choice: { label: "Depends on a choice", mark: "no" },
  closed: { label: "Cut off this run", mark: "closed" },
  unknown: { label: "Unknown", mark: "unknown" },
};

function amountText({ amount, at_least: atLeast }) {
  return `${atLeast ? "At least " : ""}${amount}`;
}

function accountText(account) {
  if (!account || account.total === null) return "Unknown";
  if (!account.total && account.at_least) return "None recorded";
  return amountText({ amount: account.total, at_least: account.at_least });
}

function neededText({ needed, collected }) {
  if (!collected || (!collected.amount && !collected.readable)) return "Unknown";
  if (!collected.amount && collected.at_least) return "None seen yet";
  return collected.amount >= needed ? `All ${needed}` : `${amountText(collected)} of ${needed}`;
}

const sumOf = (places, count) => places.reduce((sum, place) => sum + count(place), 0);

function foundText(places) {
  const total = sumOf(places, (p) => p.total);
  const unknown = sumOf(places, (p) => (p.found === null ? p.total : 0));
  const found = sumOf(places, (p) => p.found || 0);
  if (unknown === total) return { text: "unknown", mark: "unknown" };
  return {
    text: `${found} of ${total} found${unknown ? ` · ${unknown} unknown` : ""}`,
    mark: found === total ? "yes" : found ? "part" : "no",
  };
}

function placeStatus({ found, status, after }) {
  if (["found", "not_found"].includes(status)) return "";
  if (status === "unknown" && found !== null) return "May be cut off";
  return [FOUND_STATUS[status].label, after].filter(Boolean).join(" ");
}

function runText({ areas }) {
  const places = areas.flatMap((area) => area.places);
  const cutOff = sumOf(places, (p) => (p.status === "closed" ? p.total - p.found : 0));
  return `${foundText(places).text}${cutOff ? ` · ${cutOff} cut off` : ""}`;
}

const pickupsReset = (run, account, ng) =>
  ng > 0 && run.found !== null && (account?.total || 0) > run.found;

if (typeof module !== "undefined") module.exports = { accountText, neededText, foundText, placeStatus, runText, pickupsReset };
