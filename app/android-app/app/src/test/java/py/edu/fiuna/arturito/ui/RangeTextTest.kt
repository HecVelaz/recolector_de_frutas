package py.edu.fiuna.arturito.ui

import com.google.gson.JsonParser
import org.junit.Assert.assertEquals
import org.junit.Test
import py.edu.fiuna.arturito.data.SensorReading
import py.edu.fiuna.arturito.ui.components.rangeText

class RangeTextTest {
    private fun reading(status: String, value: String?) = SensorReading("range_lidar_left", "LiDAR izquierdo",
        "/range/lidar_izq", status, 10, value?.let { JsonParser.parseString(it) }, null)

    @Test fun onlyAFreshReadingShowsTheDistance() {
        val distance = """{"kind":"distance","meters":0.334}"""
        assertEquals("33 cm", rangeText(reading("fresh", distance)))
        assertEquals("Vencido", rangeText(reading("stale", distance)))
        assertEquals("Fuera de alcance", rangeText(reading("fresh", """{"kind":"out_of_range"}""")))
        assertEquals("Inválido", rangeText(reading("invalid", null)))
        assertEquals("Sin lectura", rangeText(null))
    }
}
