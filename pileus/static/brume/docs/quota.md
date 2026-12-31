# Quota

Say whether a place is nearly full.

- **Use it** for what has a limit: a disk, a budget, a number of accounts.
- **Use something else** for a task that moves toward its end ([progress](progress.md)), or to see what takes up the room ([share of a total](share.md)).

## Example

```html
<div class="quota">
  <label for="quota-memory">Memory</label>
  <p><strong><data class="number" value="11.2">11.2</data></strong> of <data class="number" value="32" data-unit="gigabyte">32 GB</data></p>
  <meter id="quota-memory" min="0" max="32" low="24" high="28.8" optimum="0" value="11.2">11.2 of 32 GB</meter>
</div>
<div class="quota">
  <label for="quota-storage">Storage</label>
  <p><strong><data class="number" value="964">964</data></strong> of <data class="number" value="1200" data-unit="gigabyte">1,200 GB</data></p>
  <meter id="quota-storage" min="0" max="1200" low="900" high="1080" optimum="0" value="964">964 of 1,200 GB</meter>
</div>
<div class="quota">
  <label for="quota-backups">Remote backups</label>
  <p><strong><data class="number" value="471.6">471.6</data></strong> of <data class="number" value="500" data-unit="gigabyte">500 GB</data></p>
  <meter id="quota-backups" min="0" max="500" low="375" high="450" optimum="0" value="471.6">471.6 of 500 GB</meter>
  <small>Full in about 9 days</small>
</div>
```

The browser chooses the color: blue whatever the color of the application, orange from `low`, red from `high`.

## Variants

**A limit that is exceeded.** This can happen to a budget. `max` is then what is used, and `high` stays the limit.

```html
<div class="quota">
  <label for="quota-leisure">Leisure</label>
  <p><strong><data class="number" value="284" data-currency="EUR">€284</data></strong> of <data class="number" value="250" data-currency="EUR">€250</data></p>
  <meter id="quota-leisure" min="0" max="284" low="225" high="250" optimum="0" value="284">€284 of €250</meter>
  <small><data class="number" value="34" data-currency="EUR">€34</data> over in December</small>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<div class="quota">` | Required. One per limit, one below the other. |
| `<label for="…">` | Required. Names the gauge. |
| `<p>` | Required. What is used, in a `<strong>`, then the limit and the unit, as [numbers](number.md). |
| `<meter>` | Required, with `min`, `max`, `value`, `optimum="0"`, and the same text as the `<p>`. |
| `low`, `high` | Required. From where to worry, then to act. |
| `<small>` | Required beyond `high`: what is going to happen, or what to do. |

## Rules

| Rule | | Check |
|---|---|---|
| **QUO-01** | The numbers are written: the gauge is not read alone. | `check.py`, review |
| **QUO-02** | In the red, a sentence says what comes next: "Full in about 9 days". The color is not enough. | review |
| **QUO-03** | Orange starts early enough to act. `low` and `high` at 75 and 90% suit a disk, at 90 and 100% a budget. | review |
| **QUO-04** | The gauge shows the value and its state in every browser. | test |

## Keyboard and screen readers

The gauge does not take the focus. It is read with its name and its value.
