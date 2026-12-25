<?php
// Run once inside the disposable Panel after migration. No Wings or mail delivery.
use App\Models\{Allocation, ApiKey, Egg, Node, Role, Schedule, Server, Subuser, Task, User};
use App\Services\Api\KeyCreationService;
use Illuminate\Support\Str;

require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

function member(string $name): User
{
    return User::create([
        'username' => $name, 'email' => "$name@example.org",
        'external_id' => "club-$name", 'password' => bcrypt(Str::random(32)),
    ]);
}

$admin = member('ada');
$admin->assignRole(Role::getRootAdmin());
$client = member('bea');
$owner = member('finn');
$egg = Egg::create([
    'name' => 'Practice arena', 'author' => 'ada@example.org',
    'docker_images' => ['Demo' => 'example.org/demo:latest'],
    'startup_commands' => ['Demo' => 'echo practice'],
    'config_stop' => 'stop', 'config_files' => '{}', 'config_logs' => '{}', 'config_startup' => '{}',
]);
$node = Node::create([
    'name' => 'Riverside', 'fqdn' => 'wings.invalid', 'scheme' => 'https',
    'memory' => 8192, 'disk' => 32768, 'cpu' => 400,
]);
foreach ([25565, 25566, 25567, 25568] as $port) {
    $slot = Allocation::create(['node_id' => $node->id, 'ip' => '192.0.2.10', 'port' => $port]);
}

// Only the Panel records exist. A real provision would contact Wings.
$uuid = (string) Str::uuid();
$server = Server::create([
    'owner_id' => $owner->id, 'node_id' => $node->id, 'allocation_id' => $slot->id,
    'egg_id' => $egg->id, 'uuid' => $uuid, 'uuid_short' => substr($uuid, 0, 8),
    'name' => 'Weekend league', 'description' => 'Practice', 'status' => null,
    'skip_scripts' => false, 'memory' => 512, 'swap' => 0, 'disk' => 2048,
    'io' => 500, 'cpu' => 100, 'startup' => 'echo practice', 'image' => 'example.org/demo:latest',
]);
$slot->update(['server_id' => $server->id]);
Subuser::create([
    'user_id' => $client->id, 'server_id' => $server->id,
    'permissions' => ['allocation.read', 'schedule.read', 'database.read', 'file.read', 'backup.read', 'user.read', 'control.stop'],
]);
$schedule = Schedule::create(['server_id' => $server->id, 'name' => 'Weekly', 'is_active' => false]);
Task::create(['schedule_id' => $schedule->id, 'sequence_id' => 1,
    'action' => 'command', 'payload' => 'say Welcome', 'time_offset' => 0]);

function issue(User $user, int $type, array $permissions = []): string
{
    $key = app(KeyCreationService::class)->setKeyType($type)->handle([
        'user_id' => $user->id, 'memo' => 'Riverside', 'allowed_ips' => [], 'permissions' => $permissions,
    ]);
    return $key->identifier . $key->token;
}

// Additional read permissions cover the database, mount, plugin and webhook pickers.
$permissions = array_fill_keys(['node', 'allocation', 'egg', 'role', 'database_host',
    'server_database', 'mount', 'plugin', 'webhook'], 1);
$permissions['user'] = 3;
$permissions['server'] = 3;
echo json_encode([
    'application' => issue($admin, ApiKey::TYPE_APPLICATION, $permissions),
    'client' => issue($client, ApiKey::TYPE_ACCOUNT),
], JSON_THROW_ON_ERROR);
