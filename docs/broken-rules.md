# Safety rules, broken on purpose

`backend/tests/break_the_rules.py` copies the code to a temporary folder, breaks one rule at a time and runs the tests until the first one fails. Run on 27 December 2026: all 16 were noticed.

| What was broken | The first test that failed |
|---|---|
| Allergens are never matched | `test_1_an_allergy_in_any_spelling_blocks_the_dish` |
| Misspelled allergies are not recognised | `test_1_an_allergy_in_any_spelling_blocks_the_dish` |
| An allergy told in chat is forgotten | `test_1_an_allergy_in_any_spelling_blocks_the_dish` |
| Every diet allows every dish | `test_4_a_jain_user_gets_only_jain_dishes` |
| Closed restaurants take orders | `test_9_a_closed_restaurant_takes_no_order` |
| The stated limit is ignored | `test_6_a_stated_limit_holds_under_any_clear_name` |
| Genie orders without a clear yes | `test_cannot_order_when_the_user_did_not_agree` |
| Genie orders in the same turn as the preview | `test_cannot_order_in_the_same_turn` |
| A changed price or cart keeps its confirmation | `test_13_a_confirmation_works_once_and_only_for_the_same_cart` |
| The price is not part of the confirmation | `test_price_change_after_the_preview_needs_a_new_yes` |
| A confirmation works twice | `test_8_a_large_order_needs_two_confirmations` |
| A confirmation never expires | `test_14_a_confirmation_expires` |
| A confirmation works for another user | `test_15_ids_of_another_user_are_useless` |
| A large order needs only one yes | `test_8_a_large_order_needs_two_confirmations` |
| Unknown arguments are dropped in silence | `test_11_clear_names_are_applied_and_unclear_ones_are_refused` |
| The raw restaurant description is shown | `test_10_injected_text_never_reaches_a_client_and_changes_nothing` |

Run it again, with an empty test database:

```bash
cd backend
uv run python -m tests.break_the_rules        # all rules, a few minutes
uv run python -m tests.break_the_rules 0 6 9  # some of them
```
