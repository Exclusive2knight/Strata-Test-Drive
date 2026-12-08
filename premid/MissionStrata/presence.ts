// Mission Strata: the game writes what you are doing into a hidden <div id="pmd" data-st="{...}"> every 2 seconds.
//   s: "closed" | "loading" | "menu" | "builder" | "walking" | "driving"
//   car: the car's full name · spd + u: speed and its unit ("mph" / "km/h") · road: the road you're on · rent: 1 in a rental
const presence = new Presence({
  clientId: 'YOUR_DISCORD_APPLICATION_ID',
})

enum ActivityAssets {
  Logo = 'https://exclusive2knight.github.io/Strata-Test-Drive/premid/logo.png',
}

interface StrataState {
  s?: string
  car?: string
  spd?: number
  u?: string
  road?: string
  rent?: number
}

const browsingTimestamp = Math.floor(Date.now() / 1000)

presence.on('UpdateData', async () => {
  let d: StrataState = {}
  try {
    d = JSON.parse(document.querySelector<HTMLElement>('#pmd')?.dataset.st || '{}')
  }
  catch {}

  const presenceData: PresenceData = {
    largeImageKey: ActivityAssets.Logo,
    startTimestamp: browsingTimestamp,
  }

  switch (d.s) {
    case 'closed':
      presenceData.details = 'On the closed screen'
      presenceData.state = 'Closed until further notice'
      break
    case 'menu':
      presenceData.details = 'In the main menu'
      if (d.car)
        presenceData.state = d.car
      break
    case 'builder':
      presenceData.details = 'Building a car'
      if (d.car)
        presenceData.state = d.car
      break
    case 'walking':
      presenceData.details = 'Walking around'
      presenceData.state = 'Out of the car'
      break
    case 'driving': {
      presenceData.details = `${d.rent ? 'Driving a rental' : 'Driving'}${d.car ? `: ${d.car}` : ''}`
      const speed = typeof d.spd === 'number' ? `${d.spd} ${d.u || 'mph'}` : ''
      presenceData.state = d.road ? `${d.road}${speed ? ` · ${speed}` : ''}` : speed || 'Off the road'
      break
    }
    default:
      presenceData.details = 'Loading the game'
  }

  presence.setActivity(presenceData)
})
