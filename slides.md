# Space-Saving Count algorithm
- Keep k=1/ε item names and counts
  - Initially zero
- Count first k items exactly !
- A new item – what to do?

- If it has a counter, increment counter
- Otherwise, replace item with least count
- And increment count

- Counters sum to n !
- Average count value is n / k = ε × n
- Smallest count min cannot be larger than ε × n
- True count of an uncounted item is between 0 and ε × n
- All items whose true count is > ε × n are stored !
