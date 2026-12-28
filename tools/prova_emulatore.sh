#!/bin/bash
# Installa il quadrante sull'emulatore Wear OS e registra cosa succede davvero.
mkdir -p out; A=adb; PK=it.arthorius.doppiaalba
$A wait-for-device; $A shell getprop ro.build.version.release > out/info.txt; $A shell wm size >> out/info.txt
$A install -r "$1" >> out/info.txt 2>&1
sleep 20
for p in $($A shell pm list packages | tr -d '\r' | sed 's/package://' | grep -E 'watchface|dwf|healthservices'); do echo "== $p" >> out/info.txt
  for q in android.permission.ACTIVITY_RECOGNITION android.permission.BODY_SENSORS android.permission.health.READ_HEART_RATE android.permission.health.READ_HEALTH_DATA_IN_BACKGROUND; do $A shell pm grant $p $q >/dev/null 2>&1; done
  $A shell dumpsys package $p | grep -E 'granted=' | grep -iE 'HEART|SENSOR|ACTIVITY_REC|HEALTH' >> out/info.txt; done
$A shell am broadcast -a "whs.USE_SYNTHETIC_PROVIDERS" com.google.android.wearable.healthservices >> out/info.txt 2>&1
$A shell am broadcast -a "whs.synthetic.user.START_RUNNING" com.google.android.wearable.healthservices >> out/info.txt 2>&1
$A shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId $PK >> out/info.txt 2>&1
sleep 15; $A shell input keyevent KEYCODE_HOME; sleep 5
$A exec-out screencap -p > out/a_dopo.png
for u in 1 2 3; do $A shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; $A shell cat /sdcard/u.xml | tr '>' '\n' | grep -oE 'text="[^"]+"|package="[^"]+"' | sort -u | head -20 >> out/info.txt; break; done
$A shell dumpsys package $PK | grep -iE 'versionName|permission' >> out/info.txt
$A logcat -c
( $A shell screenrecord --time-limit 26 --bit-rate 16000000 /sdcard/v.mp4 ) & R=$!
sleep 3; $A shell input keyevent KEYCODE_SLEEP; sleep 5; $A shell input keyevent KEYCODE_WAKEUP; wait $R; sleep 2
$A pull /sdcard/v.mp4 out/v.mp4
$A shell settings put global ambient_enabled 1; $A shell settings put secure doze_always_on 1
$A shell input keyevent KEYCODE_SLEEP; sleep 6; $A exec-out screencap -p > out/b_riposo.png
$A shell input keyevent KEYCODE_WAKEUP; for i in 0 1 2 3 4 5; do $A exec-out screencap -p > out/c_$i.png; sleep 0.7; done
sleep 6; $A exec-out screencap -p > out/d_fine.png
$A shell am broadcast -a "whs.USE_SENSOR_PROVIDERS" com.google.android.wearable.healthservices; $A emu sensor status >> out/info.txt 2>&1
for b in 70 72 75 75 75 75; do $A emu sensor set heart-rate $b >> out/info.txt 2>&1; sleep 1; done
( for k in $(seq 1 60); do $A emu sensor set heart-rate $((74 + k % 3)) >/dev/null 2>&1; sleep 1; done ) &
for v in spia finti; do $A install -r $v.apk; sleep 6; $A shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId $PK; sleep 25; for i in 0 1 2; do $A exec-out screencap -p > out/${v}_$i.png; sleep 0.6; done; done
$A shell input keyevent KEYCODE_SLEEP; sleep 4; ( $A shell screenrecord --time-limit 12 --bit-rate 16000000 /sdcard/w.mp4 ) & R=$!; sleep 1; $A shell input keyevent KEYCODE_WAKEUP; wait $R; sleep 1; $A pull /sdcard/w.mp4 out/w.mp4
$A shell dumpsys gfxinfo com.google.wear.watchface.runtime | head -30 > out/gfx.txt; $A shell dumpsys meminfo com.google.wear.watchface.runtime | grep -E 'TOTAL|Graphics|Native' > out/mem.txt
$A logcat -d | grep -iE "watchface|WatchFace|dwf|$PK|heart" | grep -viE 'chatty|ActivityThread|Finsky|onDataReceived' | tail -900 > out/log.txt
exit 0
