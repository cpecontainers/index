# index

The list of applications in the [cpecontainers](https://cpecontainers.io)
catalogue: software that runs on broadband gateways.

`apps.yaml` names GitHub repositories and nothing else. Everything the
catalogue shows about an app is read from that repository's latest
release when the site is built. There is no other place a listing is
stored, so changing a listing means publishing a release, not editing
this repository.

```yaml
apps:
  - repo: cpecontainers/app-sample-probe
```

## Getting listed

Open a pull request adding one line to `apps.yaml`, in alphabetical
order. The repository must be public, on github.com, and its latest
release must carry:

- `app.yaml` at the release tag, in the format the
  [app template](https://github.com/cpecontainers/app-template) defines
- a version in the tag, such as `v0.1.0`
- `image.txt`, one line naming the image by digest
- `SHA256SUMS`, with each binary it names attached to the release

The template produces all of these. An app built another way can be
listed if its releases carry the same files.

CI checks that each entry is a public, unarchived repository on
github.com. It does not check the release. A repository whose latest
release has no valid `app.yaml` stays in this list and is left out of
the catalogue until a release fixes it.

## What an app can need: features.yaml

`features.yaml` names what an app can need from a gateway: network
access, parts of the data model, pieces of the gateway itself, and
servers outside it. An app lists what it needs under `spec.requires` in
its `app.yaml`, by these names, as required or optional. The catalogue
shows each with its description, at
[cpecontainers.io/features](https://cpecontainers.io/features/).

The same list is a request to gateway vendors: each entry says how a
gateway provides the feature, by a standard interface where there is
one, and marks where there is none.

A new feature is added by pull request. A name, once an app uses it, is
not renamed.

## What gets listed

Applications for broadband gateways, installed through a standard
interface: USP or TR-069 software module management. A listing
describes standard interfaces and open firmware only (USP, TR-069,
TR-181 `SoftwareModules`, OCI, OpenWrt, prplOS, RDK-B). An entry is
removed if its repository describes a vendor's firmware internals, or
carries an operator's name, a serial number, an address or a
credential.

Being listed is not an endorsement. The catalogue marks apps published
by the cpecontainers organisation apart from everyone else's.

## Limitations

- GitHub only. A repository hosted elsewhere cannot be listed.
- One app per repository, and only its latest release is shown.
- The formats are `cpecontainers.io/v1alpha1`, a draft, and may change.

cpecontainers is maintained by ispx and is not affiliated with the
Broadband Forum.
