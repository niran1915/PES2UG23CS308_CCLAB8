import raftos
import asyncio
import sys
import logging

# ✅ Define ports for all 5 nodes
PORTS = {
    1: 8001,
    2: 8002,
    3: 8003,
    4: 8004,
    5: 8005
}

# ✅ Define hosts (must match docker-compose IPs)
HOSTS = {
    1: "172.28.0.2",
    2: "172.28.0.3",
    3: "172.28.0.4",
    4: "172.28.0.5",
    5: "172.28.0.6"
}

# ✅ Dynamically generate cluster list
def get_cluster():
    return [f"{HOSTS[i]}:{PORTS[i]}" for i in sorted(HOSTS.keys())]

async def main(node_id):
    # ✅ Validate node_id
    if node_id not in HOSTS:
        print(f"Invalid node_id: {node_id}")
        sys.exit(1)

    port = PORTS[node_id]
    host = HOSTS[node_id]

    node_address = f"{host}:{port}"
    cluster = get_cluster()

    print(f"\n🚀 Starting Node {node_id} at {node_address}", flush=True)
    print(f"📡 Cluster Members: {cluster}\n", flush=True)

    # ✅ Register node with RAFT cluster
    await raftos.register(node_address, cluster=cluster)

    last_leader = None

    # ✅ Continuous monitoring loop
    while True:
        try:
            leader = raftos.get_leader()

            # 🔄 Detect leader change
            if leader != last_leader:
                print(f"[Node {node_id}] 🔄 Leader changed: {leader}", flush=True)
                last_leader = leader

            # 👑 If current node is leader
            if leader == node_address:
                print(f"[LEADER Node {node_id}] 👑 I am the leader", flush=True)

            # ⏳ If no leader yet
            elif leader is None:
                print(f"[Node {node_id}] ⏳ Waiting for leader election...", flush=True)

            # 👥 Follower state
            else:
                print(f"[FOLLOWER Node {node_id}] ➡️ Current leader: {leader}", flush=True)

        except Exception as e:
            print(f"[Node {node_id}] ❌ Error: {e}", flush=True)

        await asyncio.sleep(5)


if __name__ == "__main__":
    # ✅ Input validation
    if len(sys.argv) < 2:
        print("Usage: python node.py <node_id>")
        sys.exit(1)

    try:
        node_id = int(sys.argv[1])
    except ValueError:
        print("Node ID must be an integer")
        sys.exit(1)

    # ✅ Logging setup
    logging.basicConfig(level=logging.INFO)

    # ✅ Run async loop
    asyncio.run(main(node_id))