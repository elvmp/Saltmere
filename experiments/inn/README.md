# The Last Room · the five-seat inn experiment

A small story at the Lantern House. This earlier browser prototype uses a static inn illustration. For the explorable 3D port, [launch the Unreal preview](https://github.com/elvmp/Saltmere/blob/main/PLAY.md).

## Start offline

Use the **Saltmere-Inn.zip** release asset. It includes Node.js 24 for Windows x64 and Linux x86-64, three runtime dependencies and their licenses. Extract it to a writable directory. On Windows double-click **Open Inn.cmd**. On Linux run `bash open-inn.sh`. Open [127.0.0.1:4188](http://127.0.0.1:4188/) in your browser and leave the terminal open. Stop with Ctrl+C. For Linux, extract to a filesystem where programs can run.

## From the repository

With Node.js 24 and npm installed, run the following in `experiments/inn`.

```sh
npm ci --ignore-scripts
npm test
npm start
```

`npm run smoke` needs Google Chrome. It opens five isolated headless clients and checks private invitations, takeover, the room race, wages and a shared decision. The old native room harness in `test/native.mjs` and `materials.py` document a retired integration. They do not connect this server to the current Unreal project.

## One tide at the counter

1. Open a guest seat. Ask Mara about the *Starling*. Check your purse, then carry a crate for six crowns.
2. To fill another seat, use a separate browser profile on this machine. For a particular character open its link from the generated `.saltmere/invitations.txt`. The People menu starts a private conversation with another seat. Two guests can try to buy the last room. Check who received a receipt and who kept their eight crowns.
3. Read the ship's ledger and choose whether to ring the bell or hide the page. Open the journal in another client to see the news.
4. Occupy Mara's seat and let the automatic stand-in take a shift. Return to the counter and check what a bystander can see.

The server listens on loopback by default. Keep the experiment local. Invitation links act as seat credentials. Keep them out of commits, screenshots and public messages. The `.saltmere` directory holds local state. To replay from scratch, stop the server and keep a backup of that directory under a different name. The next launch starts a new world.

## Voice and privacy

The default fallback uses scripted responses and can use a locally installed speech voice. No account is needed. The optional cloud adapters are off by default. Anyone evaluating them should read `server/voice.js` and `.env.example` before connecting services. Obtain participant consent before sending text or audio off the device. Use only a local, ignored `.env` and set spending limits independently. The offline release scripts force cloud mode off and bind only to loopback.

Original code licensing is undecided. The bundle preserves the Node, ws and font licenses. No service credentials or saved sessions belong in the repository.
