package com.streamdeckhp.app

import android.content.Context
import kotlin.random.Random

/** Pengaturan HP (setara localStorage "sd" di versi web) */
class Prefs(ctx: Context) {
    private val sp = ctx.getSharedPreferences("sd", Context.MODE_PRIVATE)

    var host: String?
        get() = sp.getString("host", null)
        set(v) = sp.edit().apply { if (v == null) remove("host") else putString("host", v) }.apply()
    var token: String?
        get() = sp.getString("token", null)
        set(v) = sp.edit().apply { if (v == null) remove("token") else putString("token", v) }.apply()
    var pc: String?
        get() = sp.getString("pc", null)
        set(v) = sp.edit().apply { if (v == null) remove("pc") else putString("pc", v) }.apply()
    /** Ukuran tombol dalam persen. 100 (maksimal) = grid pas memenuhi layar perangkat ini, jadi HP dan tablet otomatis beda */
    var zoom: Int
        get() = sp.getInt("zoom", 100).coerceIn(40, 100)
        set(v) = sp.edit().putInt("zoom", v.coerceIn(40, 100)).apply()
    /** Jarak antar tombol dalam dp */
    var gap: Int
        get() = sp.getInt("gap", 8).coerceIn(0, 24)
        set(v) = sp.edit().putInt("gap", v.coerceIn(0, 24)).apply()
    var sleep: Int
        get() = sp.getInt("sleep", 0)
        set(v) = sp.edit().putInt("sleep", v).apply()

    /** Nomor unik HP, dipakai sebagai nama perangkat ("HP 123") */
    val id: Int
        get() {
            var v = sp.getInt("id", 0)
            if (v == 0) {
                v = Random.nextInt(100, 1000)
                sp.edit().putInt("id", v).apply()
            }
            return v
        }

    /** Putuskan dari PC: semuanya dihapus kecuali nomor HP */
    fun reset() {
        val i = id
        sp.edit().clear().putInt("id", i).apply()
    }
}
