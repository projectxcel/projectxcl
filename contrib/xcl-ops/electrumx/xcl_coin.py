

# ---- Project Excelsior (XCL) -------------------------------------------
# Appended to electrumx/lib/coins.py by patch_coins.py at image build time.
# Litecoin 0.21-based scrypt coin; MWEB is never active on mainnet, but the
# Litecoin deserializer handles plain SegWit blocks too.
class ProjectExcelsior(Coin):
    NAME = "ProjectExcelsior"
    SHORTNAME = "XCL"
    NET = "mainnet"
    XPUB_VERBYTES = bytes.fromhex("0488b21e")
    XPRV_VERBYTES = bytes.fromhex("0488ade4")
    P2PKH_VERBYTE = bytes.fromhex("4b")          # 75 -> addresses start with X
    P2SH_VERBYTES = (bytes.fromhex("1c"), bytes.fromhex("32"))  # 28, 50
    WIF_BYTE = bytes.fromhex("b0")               # 176
    GENESIS_HASH = ("94e01e42b72f879cb8db253ce2d74b74"
                    "9c338e73e428aff2bf6dd75db6ddf316")
    DESERIALIZER = getattr(lib_tx, "DeserializerLitecoin", lib_tx.DeserializerSegWit)
    TX_COUNT = 30000
    TX_COUNT_HEIGHT = 26000
    TX_PER_BLOCK = 2
    RPC_PORT = 9332
    REORG_LIMIT = 800
    PEERS = []
