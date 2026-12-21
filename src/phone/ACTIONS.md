# Game action reference

All 71 actions pass through `onAction(action, payload)`. Missing payloads use `{}`. The demo reducer is in `source/core.js`; the real game host decides the actual effects.

| Action | Payload |
|---|---|
| `bank.transfer` | to, amount |
| `bank.payBill` | id |
| `wallet.topUp` | amount |
| `wallet.useTransit` | No fields |
| `wallet.key` | locked (boolean) |
| `garage.select` | id |
| `garage.buy` | id |
| `garage.sell` | id |
| `garage.tune` | power (hp), suspension, traction |
| `jobs.accept` | id: airport / parcel / food |
| `jobs.cancel` | No fields |
| `jobs.complete` | No fields |
| `auction.bid` | amount |
| `auction.settle` | No fields |
| `lottery.buy` | numbers: six distinct integers 1–49 |
| `lottery.draw` | No fields |
| `lottery.claim` | id (ticket) |
| `lottery.nextRound` | No fields |
| `uber.request` | type: UberX / Comfort / XL, to |
| `uber.advance` | No fields |
| `uber.cancel` | No fields |
| `rental.reserve` | id (vehicle), days: 1–14 |
| `rental.return` | No fields |
| `navigation.start` | destination, provider, mode |
| `navigation.stop` | No fields |
| `maps.report` | type |
| `messages.send` | id (existing thread) or name (new recipient), text |
| `messages.read` | id |
| `mail.send` | to, subject, body |
| `mail.read` | id |
| `mail.delete` | id |
| `phone.call` | number, name (optional) |
| `phone.end` | No fields |
| `phone.mute` | No fields |
| `phone.speaker` | No fields |
| `contacts.add` | name, number |
| `clock.alarm.add` | time (HH:mm), label |
| `clock.alarm.fire` | id, day (date key) |
| `clock.alarm.toggle` | id |
| `clock.alarm.delete` | id |
| `clock.timer.start` | seconds (optional when resuming) |
| `clock.timer.pause` | No fields |
| `clock.timer.reset` | No fields |
| `clock.timer.finish` | No fields |
| `clock.stopwatch.start` | No fields |
| `clock.stopwatch.pause` | No fields |
| `clock.stopwatch.reset` | No fields |
| `clock.stopwatch.lap` | No fields |
| `calendar.add` | title, date (YYYY-MM-DD), time (HH:mm) |
| `calendar.delete` | id |
| `photos.favorite` | id |
| `photos.delete` | id |
| `settings.change` | key, value |
| `weather.city` | city |
| `music.update` | track, playing, position, volume, shuffle, repeat (any subset) |
| `music.like` | track |
| `store.install` | id (app) |
| `store.uninstall` | id (app) |
| `stocks.watch` | symbol |
| `browser.navigate` | url, title (optional) |
| `browser.history` | delta: -1 / 1 |
| `browser.newTab` | No fields |
| `browser.switchTab` | id |
| `browser.closeTab` | id |
| `browser.bookmark` | No fields |
| `search.query` | query |
| `phone.openApp` | id (app), optional context |
| `photos.share` | id |
| `browser.openExternal` | url |
| `weather.applyToGame` | condition, temperatureF |
| `calendar.navigate` | No fields |

`jobs.complete`, `auction.settle`, `lottery.draw`, `lottery.nextRound` and `uber.advance` are exposed as simulation buttons in standalone previews. In connected game mode, actual delivery completion, auction timing, lottery results and driver movement should come from the game host.

`clock.timer.finish` and `clock.alarm.fire` are automatic clock events while the relevant app is mounted. The host can acknowledge them and update the phone state. `photos.share`, `search.query`, `browser.openExternal`, `weather.applyToGame`, `calendar.navigate` and `phone.openApp` are handoff actions; the demo reducer does not connect to an outside service.
