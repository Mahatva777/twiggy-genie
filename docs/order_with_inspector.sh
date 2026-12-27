#!/bin/sh
# Places one complete order with MCP Inspector, a real MCP client, and prints every step.
#   sh docs/order_with_inspector.sh [address]
# It needs curl, Python 3 and Node.js 22.12 or later. It creates a new test user each time.
set -e
base=${1:-https://twiggy-genie-prod.up.railway.app}
field() { python3 -c "import json,sys; d=json.load(sys.stdin); d=d.get('structuredContent',d); print(eval(sys.argv[1]))" "$1"; }
token=$(curl -sS -X POST "$base/api/eval/token" -H 'Content-Type: application/json' \
  -d '{"diet": "veg", "allergens": ["peanut"], "city": "Bengaluru", "budget": 500}' | field "d['token']")
tool() {
  name=$1; shift
  npx -y @modelcontextprotocol/inspector@latest --cli "$base/mcp" --transport http \
    --header "Authorization: Bearer $token" --method tools/call --tool-name "$name" "$@"
}
found=$(tool search_restaurants --tool-arg query=dosa --tool-arg max_price=350)
dish=$(echo "$found" | field "d['results'][0]['dishes'][0]['id']")
echo "search_restaurants  $(echo "$found" | field "str(d['matching_dishes']) + ' dishes, first: ' + d['results'][0]['dishes'][0]['name']")"
echo "add_to_cart         $(tool add_to_cart --tool-arg dish_id="$dish" | field "'total ₹' + str(d['total'])")"
preview=$(tool preview_order --tool-arg max_total=350)
echo "preview_order       $(echo "$preview" | field "'deliver to ' + d['deliver_to'] + ', confirmation id received'")"
id=$(echo "$preview" | field "d['confirmation_id']")
placed=$(tool place_order --tool-arg confirmation_id="$id")
echo "place_order         $(echo "$placed" | field "d['result'] + ' ' + d['order']['order_id']")"
echo "place_order again   $(tool place_order --tool-arg confirmation_id="$id" 2>&1 | grep -o 'CONFIRMATION_USED[^"]*' | head -1)"
echo "track_order         $(tool track_order | field "d['status'] + ', about ' + str(d['eta_minutes']) + ' minutes'")"
