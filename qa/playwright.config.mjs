import {defineConfig} from '@playwright/test';
import path from 'node:path';import {fileURLToPath} from 'node:url';
const cwd=path.dirname(fileURLToPath(import.meta.url));
export default defineConfig({testDir:'.',testMatch:'portfolio.spec.mjs',timeout:60000,workers:1,use:{baseURL:'http://127.0.0.1:8799',trace:'retain-on-failure',reducedMotion:'reduce'},webServer:{command:'node ../scripts/qa-server.mjs ../dist',cwd,url:'http://127.0.0.1:8799/',reuseExistingServer:false,timeout:20000},projects:[{name:'desktop',use:{viewport:{width:1440,height:900}}},{name:'mobile',use:{viewport:{width:390,height:844},isMobile:true,hasTouch:true}}]});
