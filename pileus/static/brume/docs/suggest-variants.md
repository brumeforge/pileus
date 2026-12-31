# Field with suggestions: variants

The contract and the rules are in [Field with suggestions](suggest.md): read it first.

## Variants

**Options under titles**, with `<optgroup>`. The current value is ticked when the list opens.

```html
<div class="field">
  <label for="timezone">Time zone</label>
  <select class="input" id="timezone" name="timezone" data-suggest="No time zone matches “{text}”" required>
    <optgroup label="Europe">
      <option value="Europe/Athens">Athens (UTC+2)</option>
      <option value="Europe/Brussels">Brussels (UTC+1)</option>
      <option value="Europe/Lisbon">Lisbon (UTC)</option>
      <option value="Europe/Paris">Paris (UTC+1)</option>
    </optgroup>
    <optgroup label="Americas">
      <option value="America/Cayenne">Cayenne (UTC−3)</option>
      <option value="America/Martinique">Fort-de-France (UTC−4)</option>
      <option value="America/Montreal" data-words="Quebec Toronto">Montreal (UTC−5)</option>
      <option value="America/Miquelon">Saint-Pierre (UTC−3)</option>
    </optgroup>
    <optgroup label="Indian Ocean">
      <option value="Indian/Mayotte" selected>Mayotte (UTC+3)</option>
      <option value="Indian/Reunion">Réunion (UTC+4)</option>
    </optgroup>
  </select>
</div>
```

**Optional.** Without `required`, the option without a value is chosen like the others. Emptying the field does the same.

```html
<div class="field">
  <label for="referent">Contact person <span class="optional">(optional)</span></label>
  <p class="hint" id="referent-hint">Receives the access requests.</p>
  <select class="input" id="referent" name="referent" data-suggest="Nobody matches “{text}”" aria-describedby="referent-hint">
    <option value="">None</option>
    <option value="12">Anne-Sophie Vandenbroucke-Delacourt</option>
    <option value="7">Camille Roussel</option>
    <option value="31">Inès Carpentier</option>
    <option value="4" selected>Noé Lambert</option>
    <option value="9">Sacha Morel</option>
  </select>
</div>
```

**An option left out.** With `disabled`, an option stays in the HTML but is not offered. The hint says why, if people may look for it.

```html
<div class="field">
  <label for="room">Meeting room</label>
  <p class="hint" id="room-hint">The Library is closed until January 15.</p>
  <select class="input" id="room" name="room" data-suggest="No room matches “{text}”" aria-describedby="room-hint" required>
    <option value="">Choose a room</option>
    <option value="1">Attic</option>
    <option value="2">Garden room</option>
    <option value="3" disabled>Library</option>
    <option value="4">Workshop</option>
  </select>
</div>
```
