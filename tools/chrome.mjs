// Headless Chrome for the checking tools: on the graphics card when there is one, software rendering otherwise (SOFT=1 forces it). FIREFOX=/usr/bin/firefox takes that browser instead.
import { accessSync, constants } from 'node:fs'
import puppeteer from 'puppeteer-core'
const ok = p => { try { accessSync(p, constants.R_OK); return true } catch { return false } }
export const soft = !!process.env.SOFT || !['/dev/nvidia0', '/dev/dri/renderD128'].some(ok)
export const launch = (more = [], protocolTimeout = 240000) => puppeteer.launch(process.env.FIREFOX ? { browser: 'firefox', executablePath: process.env.FIREFOX, headless: true, protocolTimeout, userDataDir: process.env.FOXDIR } : { executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', headless: true, protocolTimeout, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--mute-audio', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', ...(soft ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--use-gl=angle', '--use-angle=gl-egl']), ...more] })
