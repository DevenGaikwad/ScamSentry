package `in`.deven.scamsentry.core

import org.json.JSONObject
import org.json.JSONArray
import org.json.JSONTokener
import kotlin.math.*

/** Research schema 2. Never loaded as a fallback by the shipping application. */
class ResearchBlockModel(json: String) : MessageModel {
    private data class Block(val kind: String,val vocabulary: Map<String,Int>,val idf: DoubleArray,val weight: Double)
    private val blocks: List<Block>
    private val coefficients: Array<DoubleArray>
    private val intercept: DoubleArray
    private val temperature: Double
    override val id: String
    override val confidence: Double
    override val margin: Double
    init {
        val tokens = JSONTokener(json)
        val model = JSONObject(tokens)
        require(tokens.nextClean() == '\u0000')
        require(finiteNumber(model.get("schema_version")) == 2.0 && model.get("final_l2") == false)
        require(model.getString("normalizer")==TextContract.VERSION && model.getString("privacy_transform")=="typed_tokens_v1")
        require(model.getJSONArray("classes").toString()=="[\"ordinary\",\"promotional-or-spam\",\"smishing-like\"]")
        id = model.get("model_id") as? String ?: error("Invalid research model identifier")
        require(id.isNotBlank())
        val array=model.getJSONArray("blocks");require(array.length() in 1..2)
        blocks=(0 until array.length()).map { i ->
            val b=array.getJSONObject(i);val kind=b.getString("kind");require(kind in listOf("char","word"))
            require(b.getString("feature_version")==if(kind=="char") TextContract.VERSION else "ascii_words_2plus_ngrams_v1")
            require(b.getJSONArray("ngram_range").toString()==if(kind=="char") "[3,5]" else "[1,2]")
            require(b.get("sublinear_tf") == true && b.get("l2_normalize") == true)
            val terms=b.getJSONArray("vocabulary");require(terms.length() in 1..60000)
            val vocabulary = (0 until terms.length()).associate { index ->
                val term = terms.get(index)
                require(term is String && term.isNotEmpty())
                term to index
            }
            require(vocabulary.size == terms.length())
            val ids=b.getJSONArray("idf");require(ids.length()==terms.length())
            val idf = DoubleArray(ids.length()) { finiteNumber(ids.get(it)).also { value -> require(value > 0) } }
            val weight = finiteNumber(b.get("weight"))
            require(weight > 0)
            Block(kind,vocabulary,idf,weight)
        }
        require(blocks.map { it.kind }.distinct().size==blocks.size)
        val total=blocks.sumOf { it.vocabulary.size };val cs=model.getJSONArray("coefficients");require(cs.length()==3)
        coefficients = Array(3) { classIndex ->
            val row = cs.getJSONArray(classIndex)
            require(row.length() == total)
            DoubleArray(total) { finiteNumber(row.get(it)) }
        }
        val ints=model.getJSONArray("intercept");require(ints.length()==3)
        intercept = DoubleArray(3) { finiteNumber(ints.get(it)) }
        temperature = finiteNumber(model.get("temperature"))
        require(temperature > 0)
        val policy=model.getJSONObject("policy");require(policy.getString("version")=="ordinal_v1")
        confidence = finiteNumber(policy.get("confidence"))
        margin = finiteNumber(policy.get("margin"))
        require(confidence in 0.0..1.0 && margin in 0.0..1.0)
    }

    private fun finiteNumber(value: Any): Double {
        require(value is Number && value.toDouble().isFinite())
        return value.toDouble()
    }

    fun predictContract(text: String): JSONObject {
        val weights=linkedMapOf<Int,Double>();val norms=mutableListOf<Double>();var offset=0
        for(b in blocks) {
            val features=if(b.kind=="char") TextContract.features(TextContract.minimize(text)) else {
                val tokens=Regex("[a-z]+(?:'[a-z]+)?").findAll(TextContract.normalize(TextContract.minimize(text))).map { it.value }.filter { it.length>=2 }.toList()
                buildList { for(n in 1..2) for(i in 0..(tokens.size-n)) add(tokens.subList(i,i+n).joinToString(" ")) }
            }
            val counts=linkedMapOf<Int,Int>()
            for(f in features) { val i=b.vocabulary[f]?:continue;counts[i]=(counts[i]?:0)+1 }
            val raw = counts.mapValues { (index, count) -> (1 + ln(count.toDouble())) * b.idf[index] }
            val norm = sqrt(raw.values.sumOf { it * it })
            require(norm.isFinite())
            norms.add(norm)
            if(norm>0) for((i,v) in raw) weights[offset+i]=v/norm*b.weight
            offset+=b.vocabulary.size
        }
        val logits=(0..2).map { k -> intercept[k]+weights.entries.sumOf { (i,v) -> coefficients[k][i]*v } }
        val norm = sqrt(weights.values.sumOf { it * it })
        require(logits.all { it.isFinite() } && norm.isFinite())
        val exps=logits.map { exp((it-logits.max())/temperature) };val sum=exps.sum()
        return JSONObject().put("normalized",TextContract.normalize(TextContract.minimize(text))).put("logits",JSONArray(logits)).put("probabilities",JSONArray(exps.map { it/sum })).put("active_count",weights.size).put("norm",norm).put("block_norms",JSONArray(norms))
    }
    override fun infer(text: String): ScoredMessage {
        val p=predictContract(text)
        fun list(key: String)=(0..2).map { p.getJSONArray(key).getDouble(it) }
        return ScoredMessage(Estimate(p.getString("normalized"),list("logits"),list("probabilities"),p.getInt("active_count"),p.getDouble("norm")),emptyList())
    }
}
