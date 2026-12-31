# Plans

Compare a few offers, and choose one.

- **Use it** for two to four offers that differ on the same points.
- **Use something else** for one offer ([fact list](facts.md)), or for a list to sort or filter ([table](table.md)).

On a phone, the plans stay side by side and the name of each line goes above it. The prices stay in sight while one reads.

## Example

```html
<table class="plans">
  <caption class="visually-hidden">The three plans compared</caption>
  <thead>
    <tr>
      <td></td>
      <th scope="col"><span>Desk</span><strong>$9</strong><small>a month</small></th>
      <th scope="col" class="plans-best"><span>Team</span><strong>$29</strong><small>a month</small></th>
      <th scope="col"><span>Office</span><strong>$79</strong><small>a month</small></th>
    </tr>
  </thead>
  <tbody>
    <tr><th scope="row">People</th><td>Up to 3</td><td class="plans-best">Up to 15</td><td>Up to 50</td></tr>
    <tr><th scope="row">Storage</th><td>500 GB</td><td class="plans-best">2 TB</td><td>6 TB</td></tr>
    <tr><th scope="row">An answer from us</th><td>By email, within 2 working days</td><td class="plans-best">By email, the next working day</td><td>By phone, the same day</td></tr>
  </tbody>
  <tfoot>
    <tr>
      <td></td>
      <td><a class="btn" href="#example">Choose Desk</a></td>
      <td class="plans-best"><a class="btn btn-primary" href="#example">Choose Team</a></td>
      <td><a class="btn" href="#example">Choose Office</a></td>
    </tr>
  </tfoot>
</table>
```

## Contract

| Class or element | Role |
|---|---|
| `<table class="plans">` | Required, with a `<caption>` that names it. |
| `<thead>` | An empty `<td>`, then a `<th scope="col">` for each plan: its name in a `<span>`, its price in a `<strong>`, the period in a `<small>`. |
| `<th scope="row">` | What the line compares. |
| `<tfoot>` | An empty `<td>`, then one button for each plan. |
| `plans-best` | Optional, on every cell of the plan put forward. One plan only. |

## Rules

| Rule | | Check |
|---|---|---|
| **OFF-01** | Every cell says something: "None", never a dash, a cross or an empty cell. | `check.py`, review |
| **OFF-02** | The plan put forward is the one that suits most people, not the most expensive. Its button is the primary one. | review |
| **OFF-03** | Taxes, the length of the commitment and what happens above the limits are written next to the table. | review |
| **OFF-04** | The plans stay side by side at any width: comparing is the point. | test |
