// The passkey forms, hidden until this script can make them work.
//
// <form data-passkey="create">   creates one, with the options left in the page
// <form data-passkey="get">      confirms who is there, with the options left in the page
// <form data-passkey="sign-in">  signs in, also from the username field
const reveal = (selector) =>
  document.querySelectorAll(selector).forEach((part) => (part.hidden = false));

if (window.PublicKeyCredential) {
  document.querySelectorAll("form[data-passkey]").forEach(prepare);
  reveal("[data-with-passkeys]");
} else {
  reveal("[data-without-passkeys]");
}

function prepare(form) {
  const kind = form.dataset.passkey;
  const failures = form.querySelectorAll("[role=alert][id]");
  let offered = new AbortController();
  let asking = false;
  const remember = document.querySelector("input[type=checkbox][name=remember]");

  const send = (credential) => {
    form.elements.credential.value = JSON.stringify(credential);
    // "Stay signed in" is in the other form of the page, the one with the password.
    if (remember) form.elements.remember.disabled = !remember.checked;
    form.submit();
  };

  const options = async () => {
    if (kind !== "sign-in") {
      return JSON.parse(document.getElementById("passkey_options").textContent);
    }
    const response = await fetch(form.action, { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`The portal answered ${response.status}`);
    const answer = await response.json();
    // Signed in meanwhile, from another tab.
    if (answer.location) {
      location.assign(answer.location);
      return new Promise(() => {});
    }
    return answer.request_options;
  };

  // The browser offers the passkeys along with the saved usernames, and says nothing without any.
  const offer = async () => {
    if (!(await PublicKeyCredential.isConditionalMediationAvailable?.())) return;
    const { signal } = offered;
    try {
      send(await get(await options(), { mediation: "conditional", signal }));
    } catch (error) {
      if (!signal.aborted) console.warn(error);
    }
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (asking) return;
    asking = true;
    failures.forEach((failure) => (failure.hidden = true));
    // Only one request at a time is allowed.
    offered.abort();
    offered = new AbortController();
    try {
      send(await (kind === "create" ? create : get)(await options()));
    } catch (error) {
      console.warn(error);
      const known = [...failures].find((failure) => failure.id === error.name);
      (known ?? failures[0]).hidden = false;
      if (kind === "sign-in") offer();
    }
    asking = false;
  });
  if (kind === "sign-in") offer();
}

// From and to the JSON that the server speaks. Browsers have parseCreationOptionsFromJSON() and
// toJSON() for this, but not those of 2024, and toJSON() fails on the credentials that some
// password managers make themselves.
function toBytes(text) {
  const plain = atob(text.replaceAll("-", "+").replaceAll("_", "/"));
  return Uint8Array.from(plain, (character) => character.charCodeAt(0));
}

function toText(buffer) {
  const text = btoa(String.fromCharCode(...new Uint8Array(buffer)));
  return text.replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

function withIds(credentials = []) {
  return credentials.map((credential) => ({ ...credential, id: toBytes(credential.id) }));
}

function toJson(credential, names) {
  const present = names.filter((name) => credential.response[name]);
  return {
    id: credential.id,
    rawId: toText(credential.rawId),
    type: credential.type,
    authenticatorAttachment: credential.authenticatorAttachment,
    clientExtensionResults: credential.getClientExtensionResults(),
    response: Object.fromEntries(
      present.map((name) => [name, toText(credential.response[name])]),
    ),
  };
}

async function create({ publicKey }) {
  const credential = await navigator.credentials.create({
    publicKey: {
      ...publicKey,
      challenge: toBytes(publicKey.challenge),
      user: { ...publicKey.user, id: toBytes(publicKey.user.id) },
      excludeCredentials: withIds(publicKey.excludeCredentials),
    },
  });
  return toJson(credential, ["clientDataJSON", "attestationObject"]);
}

async function get({ publicKey }, how = {}) {
  const credential = await navigator.credentials.get({
    ...how,
    publicKey: {
      ...publicKey,
      challenge: toBytes(publicKey.challenge),
      allowCredentials: withIds(publicKey.allowCredentials),
    },
  });
  return toJson(credential, ["clientDataJSON", "authenticatorData", "signature", "userHandle"]);
}
