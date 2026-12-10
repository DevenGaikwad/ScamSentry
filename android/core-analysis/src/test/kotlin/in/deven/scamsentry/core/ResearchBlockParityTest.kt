package `in`.deven.scamsentry.core
import org.json.*
import org.junit.Assert.*
import org.junit.Test
import java.io.File
class ResearchBlockParityTest {
    private fun fixtureBundle() =
        JSONObject(File(System.getProperty("parity.dir"), "research_blocks_synthetic_v2.json").readText())
            .getJSONArray("models").getJSONObject(0).getJSONObject("bundle")

    @Test fun rejectsCoercedAndIncompleteResearchFields() {
        val changes: List<(JSONObject) -> Unit> = listOf(
            { it.put("schema_version", "2") },
            { it.put("final_l2", "false") },
            { it.put("model_id", "") },
            { it.put("temperature", "1") },
            { it.getJSONArray("intercept").put(0, "0.1") },
            { it.getJSONObject("policy").put("confidence", "0.6") },
            { it.getJSONArray("blocks").getJSONObject(0).put("weight", "1") },
            { it.getJSONArray("blocks").getJSONObject(0).getJSONArray("vocabulary").put(0, "") },
            { it.getJSONArray("coefficients").put(0, JSONArray(listOf(0.0))) },
        )
        for (change in changes) {
            val bundle = fixtureBundle()
            change(bundle)
            assertThrows(RuntimeException::class.java) { ResearchBlockModel(bundle.toString()) }
        }
        assertThrows(RuntimeException::class.java) { ResearchBlockModel(fixtureBundle().toString() + " {}") }
    }

    @Test fun realSyntheticFitWordAndHybridParity() {
        val models=JSONObject(File(System.getProperty("parity.dir"),"research_blocks_synthetic_v2.json").readText()).getJSONArray("models")
        for(i in 0 until models.length()) {
            val m=models.getJSONObject(i);val model=ResearchBlockModel(m.getJSONObject("bundle").toString());val cases=m.getJSONArray("fixtures")
            for(j in 0 until cases.length()) {
                val f=cases.getJSONObject(j);val actual=model.predictContract(f.getString("text"));val expected=f.getJSONObject("expected")
                assertEquals(expected.getString("normalized"),actual.getString("normalized"));assertEquals(expected.getInt("active_count"),actual.getInt("active_count"))
                assertEquals(expected.getDouble("norm"),actual.getDouble("norm"),1e-6)
                for(key in listOf("logits","probabilities","block_norms")) for(k in 0 until expected.getJSONArray(key).length()) assertEquals("$i/$j/$key/$k",expected.getJSONArray(key).getDouble(k),actual.getJSONArray(key).getDouble(k),1e-6)
            }
        }
    }
}
