FROM python:3.12-slim
RUN pip install --no-cache-dir "e-x==2.0.1" plyvel
COPY xcl_coin.py patch_coins.py /opt/
RUN python /opt/patch_coins.py \
 && python -c "from electrumx.lib.coins import Coin; c=Coin.lookup_coin_class('ProjectExcelsior','mainnet'); print('XCL coin class OK', c.SHORTNAME)"
RUN useradd -u 1000 -m electrumx && mkdir -p /data && chown electrumx /data
USER electrumx
VOLUME ["/data"]
CMD ["electrumx_server"]
