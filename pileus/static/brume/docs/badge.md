# Badge and tag

The badge gives the state of a thing. The tag gives the group it belongs to.

- **Use it** next to a name, in the row of a list or a table, in the header of a page.
- **Use something else** for the normal state (plain text), or when something must be explained or done ([message](message.md)).

## Badge

```html
<span class="badge badge-danger">Failed</span>
```

The color follows the severity.

```html
<span class="badge badge-danger">Suspended</span>
<span class="badge badge-warning">No second factor</span>
<span class="badge badge-success">Verified</span>
<span class="badge badge-info">In progress</span>
<span class="badge">Canceled</span>
```

## Tag

A group or a category, always neutral.

```html
<span class="tag">Family</span>
<span class="tag">Archives of the association</span>
```

## Contract

| Class or attribute | Role |
|---|---|
| `badge` | Required. Alone, it draws a state without severity: canceled, archived, disabled. |
| `badge-danger` | Failure, block, access removed. |
| `badge-warning` | To watch, incomplete. |
| `badge-success` | Expected result, when it deserves to be pointed out. |
| `badge-info` | In progress, upcoming. |
| `tag` | Tag. Does not combine with `badge`. |

A text that is too long wraps, without being cut. In a column of a [table](table.md), the badge stays on one line up to 200 px wide, a little under thirty characters: the other cells give way to it. On a selected row, the blue of `badge-info` gets deeper, to stay visible.

## Rules

| Rule | | Check |
|---|---|---|
| **ETA-01** | The badge is kept for states. A group or a category stays a neutral tag. | review |
| **ETA-02** | The word is enough to understand, without the color. | review |
| **ETA-03** | In a list, the normal state stays in plain text: only the exceptions carry a badge. | review |
| **ETA-04** | One to three words. | `check.py`, review |
| **ETA-05** | The same state has the same word and the same color in the whole application. | review |
| **ETA-06** | Neither one can be clicked. | `check.py`, review |

## Keyboard and screen readers

The word is read in its place, in the sentence, the row or the column. Where nothing says what it is about, add the context: `<span class="visually-hidden">State: </span>` before the badge.

A badge that changes while the person looks at it is not announced. If the person is waiting for that change, announce it with a [message](message.md).
