# Console Python Backend

A Flask/Vercel replacement for the server-data service used by the supplied
`ServerData.cs` and related Console client code.

## Client compatibility

The existing C# client expects:

- `GET /serverdata`
- JSON keys `min-console-version`, `admins`, and `super-admins`
- Each admin entry to contain `name` and `user-id`
- `super-admins` to contain administrator **names**, not Photon UserIds

The backend preserves those names and data types.

## Configure administrators

Edit `data/serverdata.json`:

```json
{
  "min-console-version": "1.0.1",
  "admins": [
    {
      "name": "Administrator",
      "user-id": "YOUR_PHOTON_USER_ID"
    }
  ],
  "super-admins": [
    "Administrator"
  ]
}
```

The `user-id` must match the value exposed by
`PhotonNetwork.LocalPlayer.UserId` / the remote player's `Owner.UserId`.
The super-admin entry must match the admin's `name` exactly.

Commit the updated JSON and redeploy.

## Vercel environment override

You can instead set `CONSOLE_SERVER_DATA_JSON` to the complete JSON document.
This is useful when you do not want administrator data committed to Git.

Example value:

```json
{"min-console-version":"1.0.1","admins":[],"super-admins":[]}
```

Do not use runtime writes to local JSON files as persistent storage on Vercel:
serverless filesystems are not a durable database.

## Routes

- `GET /serverdata` - exact payload consumed by the current C# client
- `GET /version` - optional version-only response
- `GET /health` - deployment health check
- `GET /assets/icon.png` and `/assets/crown.png` - optional asset routes

## Important existing hardcoded asset URL

The supplied C# currently sets `ServerData.AssetsURL` to:

`https://raw.githubusercontent.com/novaissilly/ConsoleCopies/master/ConsoleCopys/ServerData`

Therefore `Console.cs` will continue fetching `icon.png` and `crown.png` from that GitHub repository, not from this Vercel backend. To keep the C# completely unchanged, keep those two images at the existing raw GitHub paths. The `/assets/...` routes here are available if you later change `AssetsURL` to your Vercel domain.

## Deploy

1. Push this folder to a GitHub repository.
2. Import the repository into Vercel.
3. Select the Python project/runtime if prompted.
4. Deploy.
5. Test `https://YOUR-DEPLOYMENT.vercel.app/health`.
6. Test `https://YOUR-DEPLOYMENT.vercel.app/serverdata`.

To preserve the existing client without changing its URL, configure the existing
`consolecopys.vercel.app` domain to point to this Vercel project. Otherwise update
`ServerEndpoint` in the C# client to the new deployment domain.

## Security notes

The current C# client downloads the admin list and performs admin checks locally.
That is useful for client-side UI/indicators, but it is not authoritative
server-side authorization. A modified client can bypass local checks or imitate
client-originated commands. Do not treat `isadmin`, Photon custom properties,
or a nickname as proof of authorization for sensitive server operations.

This backend intentionally does not implement an unauthenticated admin-editing
route. The supplied C# files do not call one, and exposing one would let anyone
change the admin list.
