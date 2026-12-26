#!/usr/bin/env bash
# Prepare the test services: accounts, tokens and sample data.
# Usage: bench/setup.sh wordpress|nextcloud|paperless|homeassistant|gitlab|commerce|nocodb|forgejo|n8n|mastodon|pelican …
# Tokens are written to bench/.state. Run it once after "bench.py up".
set -euo pipefail
cd "$(dirname "$0")"
umask 077
PW=$(sed -n 's/^SERVICE_PASSWORD=//p' .state/env)

request() { # service, path, curl arguments
  local host=$1.bench.test path=$2; shift 2
  local port=${BENCH_TLS_PORT:-18443}
  curl -s --cacert .state/tls/ca.crt --resolve "$host:$port:127.0.0.1" "$@" "https://$host:$port$path"
}
until_ok() { # seconds, command
  local end=$((SECONDS + $1)); shift
  until "$@" >/dev/null 2>&1; do ((SECONDS < end)) || { echo "Not ready: $*" >&2; return 1; }; sleep 2; done
}

wordpress() {
  wp() {
    docker run --rm --network plugin-bench_default --user 33:33 -v plugin-bench_wordpress:/var/www/html \
      -e WORDPRESS_DB_HOST=wordpress-db -e WORDPRESS_DB_USER=root -e WORDPRESS_DB_PASSWORD=bench -e WORDPRESS_DB_NAME=wordpress \
      wordpress:cli wp "$@"
  }
  until_ok 60 wp config path
  wp core install --url=https://wordpress.bench.test --title="Riverside Coffee" --admin_user=ada --admin_password="$PW" --admin_email=ada@example.org --skip-email
  wp rewrite structure '/%postname%/'
  wp user create bea bea@example.org --role=contributor --porcelain
  wp user application-password create ada bench --porcelain > .state/wp-ada
  wp user application-password create bea bench --porcelain > .state/wp-bea
  wp term create category Recipes --porcelain
  wp term create post_tag autumn --porcelain
  wp post generate --count=110 --post_title="Coffee note"
}

nextcloud() {
  occ() { docker exec -u 33 -e NC_PASS="$PW" plugin-bench-nextcloud-1 php occ "$@"; }
  installed() { occ status | grep -q 'installed: true'; }
  until_ok 180 installed
  occ config:system:set trusted_proxies 0 --value=172.30.77.0/24
  occ app:install spreed
  occ app:install deck
  occ user:auth-tokens:add --password-from-env ada | tail -1 > .state/nc-token
}

paperless() {
  local i
  token() { request paperless /api/token/ -f --form-string username=ada --form-string password="$PW"; }
  until_ok 240 token
  token | python3 -c 'import json,sys;print(json.load(sys.stdin)["token"])' > .state/pl-token
  for i in 1 2 3 4 5 6; do
    printf 'Invoice %s\nRiverside Coffee\nTotal: %s0.00 EUR\n' "$i" "$i" > ".state/invoice-$i.txt"
    request paperless /api/documents/post_document/ -f -H "Authorization: Token $(cat .state/pl-token)" \
      --form-string title="Invoice 2026-00$i" -F "document=@.state/invoice-$i.txt"
  done
}

homeassistant() {
  until_ok 180 request homeassistant /api/onboarding -f
  docker exec -i -e PW="$PW" plugin-bench-homeassistant-1 python3 - > .state/ha-token <<'PY'
import aiohttp, asyncio, os
URL = "http://127.0.0.1:8123"
async def main():
    async with aiohttp.ClientSession(raise_for_status=True) as http:
        user = dict(client_id=URL + "/", name="Ada", username="ada", password=os.environ["PW"], language="en")
        code = (await (await http.post(URL + "/api/onboarding/users", json=user)).json())["auth_code"]
        login = dict(client_id=URL + "/", grant_type="authorization_code", code=code)
        access = (await (await http.post(URL + "/auth/token", data=login)).json())["access_token"]
        async with http.ws_connect(URL + "/api/websocket") as socket:
            await socket.receive()
            await socket.send_json(dict(type="auth", access_token=access))
            await socket.receive()
            await socket.send_json(dict(id=1, type="auth/long_lived_access_token", client_name="bench", lifespan=30))
            print((await socket.receive_json())["result"])
asyncio.run(main())
PY
}

gitlab() {
  until_ok 600 request gitlab /users/sign_in -f
  # API: full access. RO: read_api. RUNNER: registers the runner for pipelines.
  docker exec plugin-bench-gitlab-1 gitlab-rails runner '
    u = User.find_by_username("root")
    { "API" => ["api"], "RO" => ["read_api"] }.each { |n, s| puts "#{n} #{u.personal_access_tokens.create!(scopes: s, name: n, expires_at: 7.days.from_now).token}" }
    puts "RUNNER #{Ci::Runners::CreateRunnerService.new(user: u, params: { runner_type: "instance_type", run_untagged: true }).execute.payload[:runner].token}"' > .state/gl-tokens
  docker run -d --name plugin-bench-runner --network plugin-bench_default -e TOKEN="$(sed -n 's/^RUNNER //p' .state/gl-tokens)" \
    --entrypoint sh gitlab/gitlab-runner:alpine-v19.7.0 -c \
    'gitlab-runner register --non-interactive --url http://gitlab --clone-url http://gitlab --token "$TOKEN" --executor shell && exec gitlab-runner run --user root'
}

commerce() {
  docker exec plugin-bench-commerce-1 chown -R www-data: /var/www/html
  docker exec -i -u www-data -e PW="$PW" -w /var/www/html plugin-bench-commerce-1 sh -e <<'SH'
magento() { php bin/magento "$@"; }
magento setup:install --base-url=https://commerce.bench.test/ --base-url-secure=https://commerce.bench.test/ \
  --use-secure=1 --use-secure-admin=1 --use-rewrites=1 --db-host=commerce-db --db-name=commerce --db-user=root --db-password=bench \
  --admin-firstname=Ada --admin-lastname=Bench --admin-email=ada@example.org --admin-user=ada --admin-password="$PW" \
  --backend-frontname=admin --search-engine=opensearch --opensearch-host=commerce-search --opensearch-port=9200 --no-interaction
# Without this, the API gives no admin token before the second factor is set up.
magento module:disable MageOS_PasskeyAuth Magento_TwoFactorAuth
magento setup:upgrade --keep-generated
magento config:set oauth/access_token_lifetime/admin 24
magento config:set oauth/consumer/enable_integration_as_bearer 1
magento config:set payment/checkmo/active 1
magento indexer:set-mode realtime
magento indexer:reindex
magento cache:flush
SH
  request commerce /rest/V1/integration/admin/token -f -H 'Content-Type: application/json' \
    --data "{\"username\":\"ada\",\"password\":\"$PW\"}" | tr -d '"' > .state/co-token
}

mastodon() {
  local user
  for user in ada bea; do
    # The internal network has no public MX records.
    docker exec -e EMAIL_DOMAIN_ALLOWLIST=example.org plugin-bench-mastodon-1 bin/tootctl accounts create "$user" \
      --email="$user@example.org" --confirmed --approve >/dev/null || return 1
  done
  docker exec -i plugin-bench-mastodon-1 bundle exec rails runner - <<'RUBY'
reader = Account.find_local('ada')
publisher = Account.find_local('bea')
45.times do |i|
  PostStatusService.new.call(reader, text: "Riverside Coffee: tasting note #{i + 1}", visibility: :public)
end
raise 'Missing sample posts' unless reader.statuses.count == 45
[[reader, 'read:accounts read:statuses'], [publisher, 'read:accounts write:statuses']].each do |account, scopes|
  user = account.user
  raise 'Inactive test user' unless user.confirmed? && user.approved?
  app = Doorkeeper::Application.create!(name: "Bench #{account.username}", owner: user,
    redirect_uri: 'urn:ietf:wg:oauth:2.0:oob', scopes: scopes)
  Doorkeeper::AccessToken.create!(application: app, resource_owner_id: user.id, scopes: scopes)
end
RUBY
}

pelican() {
  docker exec -i plugin-bench-pelican-1 php < pelican.php > .state/pelican || return 1
  python3 -c 'import json; keys = json.load(open(".state/pelican")); assert keys["application"] and keys["client"]'
}

forgejo() {
  local service
  for service in peer legacy; do
    until_ok 120 request "$service" /api/v1/version -f
    docker exec -u git "plugin-bench-$service-1" forgejo admin user create --username bea \
      --email bea@example.org --admin --random-password --must-change-password=false >/dev/null
    local scopes=read:user,read:activitypub
    if [[ $service == peer ]]; then scopes=write:user,write:repository; fi
    docker exec -u git "plugin-bench-$service-1" forgejo admin user generate-access-token \
      --username bea --raw --token-name bench --scopes "$scopes" > ".state/fj-$service"
  done
  until_ok 120 request forgejo /api/v1/version -f
  admin() { docker exec -u git plugin-bench-forgejo-1 forgejo admin user "$@"; }
  admin create --username ada --email ada@example.org --admin --random-password --must-change-password=false >/dev/null
  for member in bea carol temporary; do
    admin create --username "$member" --email "$member@example.org" --random-password --must-change-password=false >/dev/null
  done
  token() { admin generate-access-token --username ada --raw --token-name "$1" --scopes "$2" > ".state/fj-$1"; }
  token seed write:organization,write:repository,write:issue,read:user,write:package
  token work read:organization,write:repository,write:issue,read:user,read:package
  token read read:user
  token admin read:admin,read:user
  token extra read:activitypub,read:notification,read:user
  token manage write:admin,read:user
  token flags write:admin,write:repository,read:user
  admin generate-access-token --username bea --raw --token-name reviewer --scopes write:user,write:repository,write:issue > .state/fj-reviewer
  token account write:user,write:organization,write:activitypub,write:notification,write:package,write:repository,write:issue
  post() {
    request forgejo "/api/v1/$1" -fS -H @- -H 'Content-Type: application/json' --data "$2" \
      <<< "Authorization: token $(cat .state/fj-seed)" >/dev/null
  }
  post orgs '{"username":"team"}'
  for repo in tools site; do
    post orgs/team/repos "{\"name\":\"$repo\",\"auto_init\":true,\"default_branch\":\"main\"}"
  done
  post repos/team/tools/labels '{"name":"design","color":"#009966"}'
  # Offset database IDs from repository-local issue numbers.
  post repos/team/site/issues '{"title":"Separate project"}'
  post repos/team/tools/issues '{"title":"Update the installation guide"}'
  post repos/team/tools/issues '{"title":"Add a dark theme"}'
  post repos/team/tools/releases '{"tag_name":"v1.0","name":"First release","target_commitish":"main"}'
  post repos/team/tools/contents/src/guide.md '{"content":"IyBHZXR0aW5nIHN0YXJ0ZWQK","message":"Add guide","branch":"main","new_branch":"feature/a"}'
  post repos/team/tools/pulls '{"base":"main","head":"feature/a","title":"Add guide"}'
  post repos/team/tools/wiki/new '{"title":"Home","content_base64":"SGVsbG8K","message":"Start wiki"}'
  post repos/team/tools/contents/.editorconfig '{"content":"cm9vdCA9IHRydWUKClsqXQppbmRlbnRfc3R5bGUgPSBzcGFjZQo=","message":"Editor defaults"}'
  post repos/team/tools/issues/1/comments '{"body":"First comment"}'
  post repos/team/tools/milestones '{"title":"Launch"}'
  post orgs/team/labels '{"name":"shared","color":"#007799"}'
  request forgejo /api/packages/ada/generic/manual/1.0.0/readme.txt -fS -X PUT -H @- -H 'Content-Type: application/octet-stream' --data-binary 'Guide' \
    <<< "Authorization: token $(cat .state/fj-seed)" >/dev/null || return 1
  request peer /api/v1/user/repos -fS -H @- -H 'Content-Type: application/json' \
    --data '{"name":"upstream","auto_init":true,"default_branch":"main"}' \
    <<< "Authorization: token $(cat .state/fj-peer)" >/dev/null
}

n8n() {
  until_ok 120 request n8n /healthz/readiness -f
  python3 n8n.py
}

nocodb() {
  until_ok 120 request nocodb /api/v1/health -f
  NC_PASS="$PW" python3 - <<'PY'
import json, os, subprocess
login = ""
def api(path, **body):
    out = subprocess.run(["curl", "-sf", "--cacert", ".state/tls/ca.crt", "--resolve", "nocodb.bench.test:18443:127.0.0.1",
                          "-H", "Content-Type: application/json", "-H", "@-", "--data", json.dumps(body),
                          "https://nocodb.bench.test:18443" + path], input=login, text=True, capture_output=True, check=True).stdout
    return json.loads(out)
login = "xc-auth: " + api("/api/v1/auth/user/signin", email="ada@example.org", password=os.environ["NC_PASS"])["token"]
base = api("/api/v2/meta/bases", title="Riverside")["id"]
columns = [dict(title="Title", uidt="SingleLineText", pv=True), dict(title="City", uidt="SingleLineText"), dict(title="Cups", uidt="Number")]
table = api(f"/api/v2/meta/bases/{base}/tables", table_name="Orders", title="Orders", columns=columns)["id"]
with open(".state/nocodb", "w") as file:
    file.write(json.dumps(dict(base=base, table=table, token=api("/api/v1/tokens", description="bench")["token"])))
PY
}

(($#)) || { sed -n '2,4p' "$0"; exit 2; }
pids=()
for service in "$@"; do
  case $service in
    wordpress|nextcloud|paperless|homeassistant|gitlab|commerce|nocodb|forgejo|n8n|mastodon|pelican) ;;
    *) echo "Unknown service: $service" >&2; exit 2 ;;
  esac
  ( "$service" > ".state/$service.log" 2>&1 && echo "$service ready" || { echo "$service failed, see bench/.state/$service.log" >&2; exit 1; } ) &
  pids+=($!)
done
code=0
for pid in "${pids[@]}"; do wait "$pid" || code=1; done
exit $code
