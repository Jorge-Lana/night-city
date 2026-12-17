# Night City

Turn a GitHub contribution calendar into a small animated city. Each of the 52 lots represents a week. The tallest towers mark weeks with the busiest days. Quiet weeks become parks.

[![Jorge-Lana’s latest contribution map](https://raw.githubusercontent.com/Jorge-Lana/Jorge-Lana/city-output/gitworld.svg)](https://raw.githubusercontent.com/Jorge-Lana/Jorge-Lana/city-output/gitworld.svg)

[Live profile](https://github.com/Jorge-Lana) · [Profile workflow](examples/profile.yml) · [Renderer](night_city/render.py) · [SVG validation](night_city/validate.py)

## Add it to a profile

1. Copy [examples/profile.yml](examples/profile.yml) into `.github/workflows/city.yml` in your public profile repository. The example assumes the default branch is `main` and uses the repository owner's login.
2. Set `theme` to `midnight`, `aurora` or `sunset`. Review the pinned Actions before enabling the workflow. Keep both Night City references at the same commit.
3. Merge the workflow on `main`. The first run starts when this workflow file changes. You can also run **GitHub City** manually in Actions. Only the publishing job needs permission to write to `city-output`.
4. Once the run succeeds, replace both instances of `YOUR_LOGIN` below with your GitHub login and add the line to your profile README.

```md
![My Night City](https://raw.githubusercontent.com/YOUR_LOGIN/YOUR_LOGIN/city-output/gitworld.svg)
```

The workflow updates daily at 06:23 UTC. If a query, upload or verification fails, the previous SVG stays in place. The filename keeps existing profile links working.

## Use the generator on its own

```yaml
permissions:
  contents: read
jobs:
  render:
    runs-on: ubuntu-latest
    steps:
      - uses: Jorge-Lana/night-city@38fe5a0fd1d690c52c701b10cef2046fbd86be49
        id: city
        with:
          username: ${{ github.repository_owner }}
          theme: aurora
```

The generator writes a single SVG to the runner's temporary directory and returns `steps.city.outputs.path` and `steps.city.outputs.sha256`. It never pushes. The separate `verify` action accepts `path`, `sha256` and `username` and checks a downloaded copy before checkout. The digest detects changes during transfer. It cannot vouch for the source of the data.

| Input | Default | Use |
| --- | --- | --- |
| `username` | Repository owner | GitHub user login. Set this explicitly in an organization. |
| `theme` | `midnight` | Indigo sky, teal aurora or coral sunset. |
| `token` | `github.token` | Built-in token for the GitHub GraphQL request. |

Night City queries only the login and the contribution calendar at `api.github.com/graphql`. Counts reflect what the token can see. No weather, location, repository list or browser scripts are involved. GitHub-hosted Ubuntu runners provide Bash, Python 3.10+ and `sha256sum`. All Python modules use the standard library.

## Read the map

- The total covers GitHub's full calendar. The map displays its **last 52 weeks**, including the current partial week. An extra partial week at the beginning may contribute to the total.
- A lot uses its highest daily count. Positive peaks are scaled logarithmically against the highest visible peak. Two weeks with the same peak have the same data height. Roof details and aerials vary.
- The timeline runs from oldest to newest. Gold marks the latest lot and bar. The streak counts active weeks in a row ending there, so an empty current week gives a streak of zero.
- The distant skyline, train and cars are decorative. Viewers that honor reduced motion hide traffic and stop light effects.

### Street detail

Two original vector supercars travel on opposite sides of the island. Their low noses, side intakes and Y-shaped headlights take inspiration from Lamborghini silhouettes.

![Amber and lime vector cars from the two outer roads](docs/garage.svg)

## Develop locally

```bash
python3 -B -m unittest discover -s tests -v
python3 -B -m night_city --demo --username octocat --theme sunset --output build/demo.svg
python3 -I night_city/validate.py build/demo.svg octocat
```

The demo uses synthetic data and requires no credentials. For a live local run, provide a GitHub token through the `GH_TOKEN` environment variable and omit `--demo`. Keep tokens out of arguments, files and logs.

The isometric renderer grew out of [Jorge-Lana’s profile](https://github.com/Jorge-Lana/Jorge-Lana). Earlier versions consumed a [GitWorld](https://github.com/Dasmat13/git-world-action) SVG. V3 reads the calendar directly and draws the city in Python.
